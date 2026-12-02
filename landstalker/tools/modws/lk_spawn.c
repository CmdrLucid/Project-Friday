/* lk_spawn.c (tools/modws/lk_spawn.c, copied to core/ by tools/patch_modws.py, compiled by tools/zigbuild.py / CMake): runs a helper program (the Mod Workshop's
   Python tools: langbuild / jplang / modexport / modimport) and waits for it.  Its output (stdout + stderr) goes to a log file; one extra environment variable is set
   for it.  lk_file_replace = rename over an existing file (Windows: MoveFileExW).  Linux: posix_spawn.  Windows: CreateProcessW without a console window (CREATE_NO_WINDOW), UTF-8 paths converted, the arguments quoted for the
   Windows command line; Python is told to write UTF-8 (PYTHONUTF8 / PYTHONIOENCODING).  A file of its own so that windows.h stays out of platform_sdl.c. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#include <windows.h>
static wchar_t *lk_sp_w(const char *s) { int n = MultiByteToWideChar(CP_UTF8, 0, s, -1, NULL, 0); wchar_t *w = (wchar_t *)calloc((size_t)(n > 0 ? n : 1), sizeof *w); if (w && n > 0) MultiByteToWideChar(CP_UTF8, 0, s, -1, w, n); return w; }
static void lk_sp_quote(wchar_t *out, size_t cap, size_t *o, const wchar_t *a) {   /* one argument for CommandLineToArgvW / the C runtime: "...", backslashes before a quote doubled */
    if (*o + 2 >= cap) return;
    out[(*o)++] = L'"';
    for (const wchar_t *p = a; *p && *o + 4 < cap; p++) {
        size_t bs = 0; while (*p == L'\\') { bs++; p++; }
        if (!*p) { while (bs-- && *o + 3 < cap) { out[(*o)++] = L'\\'; out[(*o)++] = L'\\'; } break; }
        if (*p == L'"') { for (size_t i = 0; i < bs * 2 + 1 && *o + 3 < cap; i++) out[(*o)++] = L'\\'; }
        else { for (size_t i = 0; i < bs && *o + 3 < cap; i++) out[(*o)++] = L'\\'; }
        out[(*o)++] = *p;
    }
    out[(*o)++] = L'"'; out[(*o)++] = L' '; out[*o] = 0;
}
int lk_spawn_run(const char *const *argv, const char *log, const char *envname, const char *envval, volatile intptr_t *handle) {
    static wchar_t cmd[16384]; size_t o = 0; cmd[0] = 0;
    for (int i = 0; argv[i]; i++) { wchar_t *a = lk_sp_w(argv[i]); if (!a) return -1; lk_sp_quote(cmd, sizeof cmd / sizeof *cmd, &o, a); free(a); }
    if (envname) { wchar_t *n = lk_sp_w(envname), *v = lk_sp_w(envval ? envval : ""); if (n && v) SetEnvironmentVariableW(n, v); free(n); free(v); }   /* (inherited by the child) */
    SetEnvironmentVariableW(L"PYTHONUTF8", L"1"); SetEnvironmentVariableW(L"PYTHONIOENCODING", L"utf-8");
    SECURITY_ATTRIBUTES sa; memset(&sa, 0, sizeof sa); sa.nLength = sizeof sa; sa.bInheritHandle = TRUE;
    wchar_t *lw = lk_sp_w(log); HANDLE h = lw ? CreateFileW(lw, GENERIC_WRITE, FILE_SHARE_READ, &sa, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL) : INVALID_HANDLE_VALUE; free(lw);
    STARTUPINFOW si; PROCESS_INFORMATION pi; memset(&si, 0, sizeof si); memset(&pi, 0, sizeof pi); si.cb = sizeof si;
    if (h != INVALID_HANDLE_VALUE) { si.dwFlags = STARTF_USESTDHANDLES; si.hStdOutput = h; si.hStdError = h; si.hStdInput = GetStdHandle(STD_INPUT_HANDLE); }
    BOOL ok = CreateProcessW(NULL, cmd, NULL, NULL, TRUE, CREATE_NO_WINDOW, NULL, NULL, &si, &pi);
    if (h != INVALID_HANDLE_VALUE) CloseHandle(h);
    if (!ok) return -1;
    if (handle) *handle = (intptr_t)pi.hProcess;
    WaitForSingleObject(pi.hProcess, INFINITE);
    DWORD code = 1; GetExitCodeProcess(pi.hProcess, &code);
    if (handle) *handle = 0;
    CloseHandle(pi.hThread); CloseHandle(pi.hProcess);
    return (int)code;
}
void lk_spawn_kill(intptr_t handle) { if (handle) TerminateProcess((HANDLE)handle, 1); }
int lk_file_replace(const char *from, const char *to) {   /* rename that replaces an existing file (Windows rename() refuses that; UTF-8 paths); 0 = ok */
    wchar_t *a = lk_sp_w(from), *b = lk_sp_w(to); BOOL ok = a && b && MoveFileExW(a, b, MOVEFILE_REPLACE_EXISTING | MOVEFILE_COPY_ALLOWED);
    free(a); free(b); return ok ? 0 : -1;
}
#else
#include <spawn.h>
#include <fcntl.h>
#include <signal.h>
#include <sys/wait.h>
extern char **environ;
int lk_spawn_run(const char *const *argv, const char *log, const char *envname, const char *envval, volatile intptr_t *handle) {
    char menv[2048]; int ne = 0, k = 0, st = 0, ret = -1; size_t nl = envname ? strlen(envname) : 0;
    if (envname) snprintf(menv, sizeof menv, "%s=%s", envname, envval ? envval : "");
    while (environ[ne]) ne++;
    char **envp = (char **)calloc((size_t)ne + 2, sizeof *envp); if (!envp) return -1;
    for (int i = 0; i < ne; i++) if (!envname || strncmp(environ[i], envname, nl) || environ[i][nl] != '=') envp[k++] = environ[i];
    if (envname) envp[k++] = menv; envp[k] = NULL;
    posix_spawn_file_actions_t fa; posix_spawn_file_actions_init(&fa);
    posix_spawn_file_actions_addopen(&fa, 1, log, O_WRONLY | O_CREAT | O_TRUNC, 0644); posix_spawn_file_actions_adddup2(&fa, 1, 2);
    pid_t pid;
    if (posix_spawn(&pid, argv[0], &fa, NULL, (char *const *)argv, envp) == 0) {
        if (handle) *handle = pid;
        if (waitpid(pid, &st, 0) == pid) ret = WIFEXITED(st) ? WEXITSTATUS(st) : -2;
        if (handle) *handle = 0;
    }
    posix_spawn_file_actions_destroy(&fa); free(envp);
    return ret;
}
void lk_spawn_kill(intptr_t handle) { if (handle > 0) kill((pid_t)handle, SIGKILL); }
int lk_file_replace(const char *from, const char *to) { return rename(from, to); }   /* (POSIX rename replaces an existing file) */
#endif
