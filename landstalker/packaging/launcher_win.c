/* Project-Friday.exe: tiny launcher of the Windows package. Starts the bundled Python with firstrun.py and passes all arguments on.
   (console program: the progress of the first start is shown as text in its window)

   ONE-FILE MODE (2026-12-04, user: 'one exe for everything'; GitHub #30 paul-met: a portable version): packaging/make_windows_zip.py appends
   the whole package as a zip to a copy of this exe, followed by a trailer (zip size, payload id, magic).  Such an exe unpacks the package
   into %LOCALAPPDATA%\Project-Friday\app ONCE per payload id (a missing or older folder is made again: the player may delete it any time),
   then starts firstrun.py from there with PF_ONEFILE = the path of this exe (firstrun.py / tools/modlayer.py keep the build folder choice
   and the Mods folder NEXT TO THE EXE, like the AppImage).  Without a trailer = the zip / installer package: python\ next to the exe. */
#include <windows.h>
#include <stdio.h>
#include <stdint.h>
#include <wchar.h>
#ifdef PF_ONEFILE
#include "miniz.h"   /* miniz (MIT, richgel999/miniz, fetched by make_windows_zip.py): reads the appended zip from the mapped exe */
#endif

/* only wait for Enter when a person is at the console (not in CI / pipes) */
static void pause_if_interactive(void) {
    DWORD mode;
    if (GetConsoleMode(GetStdHandle(STD_INPUT_HANDLE), &mode)) getchar();
}

#ifdef PF_ONEFILE
#define PF_MAGIC "PFONEFL1"   /* trailer (32 bytes at the end): uint64 zip size, 16 bytes payload id (ASCII hex), 8 bytes magic */

static void del_tree(const wchar_t *d) {   /* removes a folder with everything in it (best effort) */
    wchar_t pat[MAX_PATH * 2], p[MAX_PATH * 2]; WIN32_FIND_DATAW fd; HANDLE h;
    swprintf(pat, MAX_PATH * 2, L"%ls\\*", d);
    h = FindFirstFileW(pat, &fd);
    if (h != INVALID_HANDLE_VALUE) {
        do {
            if (!wcscmp(fd.cFileName, L".") || !wcscmp(fd.cFileName, L"..")) continue;
            swprintf(p, MAX_PATH * 2, L"%ls\\%ls", d, fd.cFileName);
            if (fd.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) del_tree(p);
            else { SetFileAttributesW(p, FILE_ATTRIBUTE_NORMAL); DeleteFileW(p); }
        } while (FindNextFileW(h, &fd));
        FindClose(h);
    }
    RemoveDirectoryW(d);
}

static void make_parents(wchar_t *path) {   /* creates every folder of path up to its last '\' */
    wchar_t *s;
    for (s = path + 3; *s; s++) if (*s == L'\\') { *s = 0; CreateDirectoryW(path, NULL); *s = L'\\'; }
}

static size_t write_cb(void *op, mz_uint64 ofs, const void *buf, size_t n) {
    DWORD w = 0; (void)ofs;
    return WriteFile((HANDLE)op, buf, (DWORD)n, &w, NULL) && w == n ? n : 0;
}

/* 1 = app holds the package of this exe (unpacked now or before), 0 = no payload (zip package), -1 = error (message printed) */
static int onefile_prepare(const wchar_t *exe, wchar_t *app) {
    HANDLE f, map; LARGE_INTEGER sz; const uint8_t *base; uint64_t zsize; char id[17]; wchar_t idfile[MAX_PATH + 32], tmp[MAX_PATH + 16], old[MAX_PATH + 32];
    wchar_t local[MAX_PATH]; mz_zip_archive z; mz_uint i, n; int rc = -1;
    f = CreateFileW(exe, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_DELETE, NULL, OPEN_EXISTING, 0, NULL);
    if (f == INVALID_HANDLE_VALUE || !GetFileSizeEx(f, &sz) || sz.QuadPart < 64) { if (f != INVALID_HANDLE_VALUE) CloseHandle(f); return 0; }
    map = CreateFileMappingW(f, NULL, PAGE_READONLY, 0, 0, NULL);
    base = map ? (const uint8_t *)MapViewOfFile(map, FILE_MAP_READ, 0, 0, 0) : NULL;
    if (!base) { if (map) CloseHandle(map); CloseHandle(f); return 0; }
    if (memcmp(base + sz.QuadPart - 8, PF_MAGIC, 8)) { rc = 0; goto out; }
    memcpy(&zsize, base + sz.QuadPart - 32, 8); memcpy(id, base + sz.QuadPart - 24, 16); id[16] = 0;
    if (zsize > (uint64_t)sz.QuadPart - 32) { fprintf(stderr, "Project-Friday.exe is damaged (download it again).\n"); goto out; }
    if (!GetEnvironmentVariableW(L"LOCALAPPDATA", local, MAX_PATH)) { fprintf(stderr, "LOCALAPPDATA is not set.\n"); goto out; }
    swprintf(app, MAX_PATH, L"%ls\\Project-Friday\\app", local);
    swprintf(idfile, MAX_PATH + 32, L"%ls\\payload_id.txt", app);
    {   /* already unpacked for this payload, and the launcher of the package is there? */
        char have[17] = {0}; DWORD r = 0; wchar_t py[MAX_PATH + 32]; HANDLE h = CreateFileW(idfile, GENERIC_READ, FILE_SHARE_READ, NULL, OPEN_EXISTING, 0, NULL);
        if (h != INVALID_HANDLE_VALUE) { ReadFile(h, have, 16, &r, NULL); CloseHandle(h); }
        swprintf(py, MAX_PATH + 32, L"%ls\\python\\python.exe", app);
        if (r == 16 && !memcmp(have, id, 16) && GetFileAttributesW(py) != INVALID_FILE_ATTRIBUTES) { rc = 1; goto out; }
    }
    printf("Project-Friday: unpacking the program files (once per version) to\n  %ls\n", app);
    swprintf(tmp, MAX_PATH + 16, L"%ls.new", app);
    del_tree(tmp);
    memset(&z, 0, sizeof z);
    if (!mz_zip_reader_init_mem(&z, base + sz.QuadPart - 32 - zsize, (size_t)zsize, 0)) { fprintf(stderr, "Project-Friday.exe is damaged (download it again).\n"); goto out; }
    n = mz_zip_reader_get_num_files(&z);
    for (i = 0; i < n; i++) {
        mz_zip_archive_file_stat st; const char *name; wchar_t wn[MAX_PATH], dst[MAX_PATH * 2]; HANDLE h; int ok; wchar_t *c;
        if (!mz_zip_reader_file_stat(&z, i, &st) || st.m_is_directory) continue;
        name = st.m_filename;
        if (!strncmp(name, "Project-Friday/", 15)) name += 15;   /* the zip holds the folder Project-Friday/ */
        if (!*name || strstr(name, "..")) continue;
        if (!MultiByteToWideChar(CP_UTF8, 0, name, -1, wn, MAX_PATH)) continue;
        for (c = wn; *c; c++) if (*c == L'/') *c = L'\\';
        swprintf(dst, MAX_PATH * 2, L"%ls\\%ls", tmp, wn);
        make_parents(dst);
        h = CreateFileW(dst, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
        if (h == INVALID_HANDLE_VALUE) { fprintf(stderr, "cannot write %ls (error %lu)\n", dst, GetLastError()); mz_zip_reader_end(&z); goto out; }
        ok = mz_zip_reader_extract_to_callback(&z, i, write_cb, h, 0);
        CloseHandle(h);
        if (!ok) { fprintf(stderr, "cannot unpack %s (disk full?)\n", name); mz_zip_reader_end(&z); goto out; }
        if (i % 500 == 0 || i + 1 == n) printf("  %u / %u files\n", i + 1, n);
    }
    mz_zip_reader_end(&z);
    {   HANDLE h; DWORD w; swprintf(idfile, MAX_PATH + 32, L"%ls\\payload_id.txt", tmp);
        h = CreateFileW(idfile, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
        if (h == INVALID_HANDLE_VALUE || !WriteFile(h, id, 16, &w, NULL)) { fprintf(stderr, "cannot write %ls\n", idfile); if (h != INVALID_HANDLE_VALUE) CloseHandle(h); goto out; }
        CloseHandle(h); }
    /* swap: the old version out of the way first (a running old Python could hold it: then it stays as app.old-N and goes next time) */
    swprintf(old, MAX_PATH + 32, L"%ls.old", app);
    del_tree(old);
    if (GetFileAttributesW(app) != INVALID_FILE_ATTRIBUTES && !MoveFileExW(app, old, 0)) {
        swprintf(old, MAX_PATH + 32, L"%ls.old-%lu", app, GetTickCount());
        if (!MoveFileExW(app, old, 0)) { fprintf(stderr, "cannot replace %ls (is Project-Friday still running?)\n", app); goto out; }
    }
    if (!MoveFileExW(tmp, app, 0)) { fprintf(stderr, "cannot rename %ls (error %lu)\n", tmp, GetLastError()); goto out; }
    del_tree(old);
    rc = 1;
out:
    UnmapViewOfFile(base); CloseHandle(map); CloseHandle(f);
    return rc;
}
#endif

int wmain(int argc, wchar_t **argv) {
    wchar_t exe[MAX_PATH], dir[MAX_PATH], py[MAX_PATH + 32], pyhome[MAX_PATH + 16], script[MAX_PATH + 32];
    wchar_t *cmd, *p, *rest;
    STARTUPINFOW si; PROCESS_INFORMATION pi; DWORD code = 1; size_t n;
    (void)argc; (void)argv;
    if (!GetModuleFileNameW(NULL, exe, MAX_PATH)) { fprintf(stderr, "cannot find my own folder\n"); return 1; }
    wcscpy(dir, exe);
    p = wcsrchr(dir, L'\\'); if (p) *p = 0;
#ifdef PF_ONEFILE
    {   wchar_t app[MAX_PATH]; int r = onefile_prepare(exe, app);
        if (r < 0) { pause_if_interactive(); return 1; }
        if (r > 0) { wcscpy(dir, app); SetEnvironmentVariableW(L"PF_ONEFILE", exe); }   /* firstrun.py: build folder choice + Mods next to this exe */
    }
#endif
    swprintf(pyhome, MAX_PATH + 16, L"%ls\\python", dir);
    swprintf(py, MAX_PATH + 32, L"%ls\\python\\python.exe", dir);
    swprintf(script, MAX_PATH + 32, L"%ls\\firstrun.py", dir);
    if (GetFileAttributesW(py) == INVALID_FILE_ATTRIBUTES) { fprintf(stderr, "python\\python.exe is missing: extract the whole zip file and start Project-Friday.exe from the extracted folder.\n"); pause_if_interactive(); return 1; }
    SetEnvironmentVariableW(L"PYTHONHOME", pyhome);
    SetEnvironmentVariableW(L"PYTHONPATH", NULL);
    SetEnvironmentVariableW(L"PYTHONUTF8", L"1");
    SetEnvironmentVariableW(L"PYTHONNOUSERSITE", L"1");
    /* the arguments after the program name, as typed */
    rest = GetCommandLineW();
    if (*rest == L'"') { rest++; while (*rest && *rest != L'"') rest++; if (*rest) rest++; }
    else { while (*rest && *rest != L' ' && *rest != L'\t') rest++; }
    n = wcslen(py) + wcslen(script) + wcslen(rest) + 16;
    cmd = (wchar_t *)malloc(n * sizeof(wchar_t));
    swprintf(cmd, n, L"\"%ls\" \"%ls\"%ls", py, script, rest);
    memset(&si, 0, sizeof si); si.cb = sizeof si;
    if (!CreateProcessW(NULL, cmd, NULL, NULL, TRUE, 0, NULL, dir, &si, &pi)) {
        fprintf(stderr, "cannot start the bundled Python (error %lu)\n", GetLastError()); pause_if_interactive(); return 1;
    }
    WaitForSingleObject(pi.hProcess, INFINITE);
    GetExitCodeProcess(pi.hProcess, &code);
    CloseHandle(pi.hProcess); CloseHandle(pi.hThread);
    if (code != 0 && code != 2) { fprintf(stderr, "\nProject-Friday stopped (code %lu). Press Enter to close this window.\n", code); pause_if_interactive(); }
    return (int)code;
}
