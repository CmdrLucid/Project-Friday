#!/usr/bin/env python3
"""Quick save as a real SAVE STATE (2026-11-29, user: root fix of the room 449 soft-lock and every scene like it, HANDOFF NEXT -313).
The old quick save (tools/patch_quicksave.py) used the GAME'S save routine: it stores room, position, items and story flags, but nothing of a running
scene. A quick save in the middle of a scene (road crew room 449: 'scene started' flag set, boulder not pushed yet) loaded into a room whose scene could
never start again (soft-lock, rec_20261129_1838).
LK_QSTATE v1 = snapshot of the whole machine at the start of a GameLoop pass ($0016DC, the same moment the old quick save used):
 * 68K work RAM (64 KB) + the CPU registers (g_m68k, without the cycle counters),
 * the VDP: our own memories (lk_vm / lk_cm / lk_vsm / VSRAM rest / sprite table cache), the command latch + register file of our data path (lkvdp.c) and
   GPGX's copies (VRAM / CRAM / VSRAM / SAT / registers, written through our register path = the same side effects as a game write),
 * sound: the YM2612 + PSG chip state (the cores the build uses: ours or GPGX's), Z80 RAM, Z80 registers, Z80 bank,
 * NOT the timing (line counter, cycle counters, FIFO, IRQ lines, the mixer position, pads): those stay as they are now, so the frame goes on normally.
Saved to its own file per file slot next to the battery save: '<save without .srm>.qs<slot>' (landstalker.qs0 .. qs3; LANDSTALKER_QSTATE_DIR=dir wins);
the old hidden SRAM quick save is still written too (fallback for builds without the state, or a state from another build: sizes / ROM differ).
Load (also only at a GameLoop pass start): the game's FadeToBlack on the current picture, then everything restored, colours 0..57 held black, the own
renderer's room caches reset (lk_o_qstate_reset), then the game's FadeInFromDarkness (the room-change fade-in) towards the SAVED palette (base palette
swapped for that one and put back afterwards) = like a room change. Refused (-> old load) when the
call stack of the recompiled code is not the one of the save (depth, shadow stack, 68K stack pointer): the C side cannot jump into other frames.
LANDSTALKER_QSTATE=0 = old quick save only.  LANDSTALKER_QS_DEBUG=1 prints what happened.
A new game in a file slot deletes its state file (like lk_qs_wipe).
Needs patch_quicksave.py, patch_qsrec.py, patch_chips.py, patch_vdpport.py before it.  Idempotent.  usage: patch_savestate.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_QSTATE v1"
core = os.path.join(root, "ext/Genesis-Plus-GX/core")

def append(path, code):
    s = open(path).read()
    if VER in s:
        return
    s = s.rstrip("\n") + "\n\n" + code.strip("\n") + "\n"
    open(path, "w").write(s)
    print(os.path.basename(path), "patched:", VER)

# ---- VDP part: in vdp_ctrl.c's translation unit (lkvdp.c is #included there, its statics are visible) ----
p = os.path.join(core, "vdp_ctrl.c")
assert '#include "lkvdp.c"' in open(p).read(), "vdp_ctrl.c: run patch_vdpport.py first"
append(p, r'''
/* ---- LK_QSTATE v1 (tools/patch_savestate.py): VDP part of the quick save state. b = NULL: size only; load = 1: restore. Timing (status, FIFO, counters,
   IRQ pending, DMA bookkeeping) is NOT part of it: it stays the current one. Returns the size, -1 = busy (a DMA is running: try at the next pass). ---- */
int lk_qst_vdp(uint8 *b, int load)
{
  int n = 0, i; uint8 r[0x20]; uint16 a0 = 0, al0 = 0; uint8 c0 = 0, p0 = 0;
#define LKQ(x) { if (b) { if (load) memcpy(&(x), b + n, sizeof(x)); else memcpy(b + n, &(x), sizeof(x)); } n += (int)sizeof(x); }
  if (b && dma_length) return -1;
  if (b && !load && lk_chip_stale) lk_chip_resync();   /* GPGX's chip memories complete before they are copied */
  LKQ(lkv) LKQ(lk_sat16) LKQ(lkv_vsx)
  if (b) { if (load) { memcpy(lk_vm, b + n, 0x10000); memcpy(lk_vsm, b + n + 0x10000, 0x50); memcpy(lk_cm, b + n + 0x10050, 0x80); } else { memcpy(b + n, lk_vm, 0x10000); memcpy(b + n + 0x10000, lk_vsm, 0x50); memcpy(b + n + 0x10050, lk_cm, 0x80); } }
  n += 0x10000 + 0x50 + 0x80;
  LKQ(sat) LKQ(vram) LKQ(cram) LKQ(vsram)
  if (b && load) memcpy(r, b + n, sizeof r); else memcpy(r, reg, sizeof r);
  if (b && !load) memcpy(b + n, reg, sizeof reg);
  n += (int)sizeof reg;
  a0 = addr; al0 = addr_latch; c0 = code; p0 = pending;
  LKQ(a0) LKQ(al0) LKQ(c0) LKQ(p0)
  if (b && load)
  {
    for (i = 0; i < 0x20; i++) { if (lkv_mode == 1) lkv_reg_w(i, r[i], m68k.cycles); else vdp_reg_w(i, r[i], m68k.cycles); }   /* the side effects of a game write (table bases, mode, window) */
    memcpy(lkv.reg, r, sizeof lkv.reg);
    addr = a0; addr_latch = al0; code = c0; pending = p0; fifo_byte_access = ((code & 0x0F) < 0x03);
    color_update_m5(0x00, *(uint16 *)&cram[border << 1]);
    for (i = 1; i < 0x40; i++) color_update_m5(i, *(uint16 *)&cram[i << 1]);
    lk_chip_resync(); lk_sat_dirty = 1;   /* pattern cache invalid, GPGX's memories from ours */
  }
#undef LKQ
  return n;
}
/* colours 0 .. n-1 black until the fade-in (CRAM of both sides) */
void lk_qst_vdp_black(int n)
{
  int i;
  for (i = 0; i < n && i < 0x40; i++) { lk_cm[2 * i] = lk_cm[2 * i + 1] = 0; *(uint16 *)&cram[i << 1] = 0; color_update_m5(i, 0); }
  if (border < n) color_update_m5(0x00, 0);
}
''')

# ---- renderer part: vdp_render.c (the own renderer's per-room caches back to their start values = the next frame loads the restored room as at game start) ----
p = os.path.join(core, "vdp_render.c")
assert "lk_o_room_load" in open(p).read(), "vdp_render.c: run patch_own.py first"
append(p, r'''
/* ---- LK_QSTATE v1 (tools/patch_savestate.py): after a state load the own renderer forgets the room it drew (it would go on drawing the old one through the
   fade-in: GPGX's narrow picture without the HUD, then one frame with the old camera votes). Same values as at program start. ---- */
void lk_o_qstate_reset(void)
{
  lk_o_room = -1; lk_o_vote_room = -1; memset(lk_o_vu, 0, sizeof lk_o_vu); memset(lk_o_vv, 0, sizeof lk_o_vv); lk_o_blanked = 0;
  lk_sm_state = 0; lk_sm_nofade = 0; lk_nb_pending = 0; lk_nb_room = -1; lk_nb_chk = -1; lk_nb_chk_room = -1;
  lk_lt_room = -2; lk_lt_dwatroom = -1; lk_dz_room = -1; lk_hz_room = -2; lk_wr_room = -2; lk_cs_room = -2; lk_om_room = -2;
}
''')

# ---- sound part: in psg.c's translation unit (our PSG / YM cores are #included there) ----
p = os.path.join(core, "sound/psg.c")
assert '#include "lksnd_ym.c"' in open(p).read(), "psg.c: run patch_chips.py first"
append(p, r'''
/* ---- LK_QSTATE v1 (tools/patch_savestate.py): sound chips of the quick save state: [int ym size][YM2612][int psg size][PSG]. The PSG's time stamp
   (first field of both cores' blobs) stays the current one. Returns the size, -1 = the stored sizes are not this build's (nothing changed). ---- */
int lk_qst_snd(uint8 *b, int load)
{
  static uint8 cur[0x8000]; int ny = YM2612SaveContext(cur), np = psg_context_save(cur + ny), n = 0;
  if (!b) return 8 + ny + np;
  if (!load) { memcpy(b, &ny, 4); memcpy(b + 4, cur, ny); memcpy(b + 4 + ny, &np, 4); memcpy(b + 8 + ny, cur + ny, np); return 8 + ny + np; }
  { int sy, sp; memcpy(&sy, b, 4); if (sy != ny) return -1; memcpy(&sp, b + 4 + ny, 4); if (sp != np) return -1; }
  YM2612LoadContext(b + 4); n = 8 + ny;
  memcpy(b + n, cur + ny, sizeof(int));   /* PSG clock = now (the delta of the change goes into this frame's buffer) */
  psg_context_load(b + n);
  return 8 + ny + np;
}
''')

# ---- Z80 part: in bus.c (the GPGX globals are visible there) ----
p = os.path.join(root, "src/bus.c")
append(p, r'''
/* ---- LK_QSTATE v1 (tools/patch_savestate.py): Z80 of the quick save state (RAM, bank, registers; its cycle counter, IRQ / NMI lines, callbacks and the
   bus request / reset state stay the current ones) ---- */
int lk_qst_z80(uint8_t *b, int load) {
    int n = 0;
#define LKQ(x) { if (b) { if (load) memcpy(&(x), b + n, sizeof(x)); else memcpy(b + n, &(x), sizeof(x)); } n += (int)sizeof(x); }
    Z80_Regs cur = Z80;
    LKQ(zram) LKQ(zbank) LKQ(Z80)
    if (b && load) { Z80.cycles = cur.cycles; Z80.daisy = cur.daisy; Z80.irq_callback = cur.irq_callback; Z80.irq_state = cur.irq_state; Z80.nmi_state = cur.nmi_state; }
#undef LKQ
    return n;
}
''')

# ---- the orchestration: in func_table.c (GameLoop hook of patch_quicksave.py, the shadow call stack) ----
p = os.path.join(root, "src/func_table.c")
s = open(p).read()
if VER not in s:
    old_save = "        bus_write8(0xFF0010u, (uint8_t)LK_QS_SLOT(slot0)); lk_call(0x001592u);   /* SaveGame */\n"
    assert s.count(old_save) == 1, "func_table.c: run patch_quicksave.py first (or its layout changed)"
    s = s.replace(old_save, "        { extern int lk_qst_save(int fs); if (lk_qst_save(slot0) < 0) { lk_qst_retry(1); lk_o_gloop(); return; } }   /* LK_QSTATE v1: the whole machine first (busy: next pass) */\n" + old_save, 1)
    old_load = "        if (!lk_qs_have(bus_read8(0xFF0010u))) { lk_snd(LK_SND_MOVE); lk_osd_say(\"NO QUICKSAVE\"); }\n"
    assert s.count(old_load) == 1, "func_table.c: quick load layout changed"
    s = s.replace(old_load, "        { extern int lk_qst_load(int fs); if (lk_qst_load(bus_read8(0xFF0010u))) { lk_o_gloop(); return; } }   /* LK_QSTATE v1: the state of this file slot, if there is a usable one */\n" + old_load, 1)
    old_take = "    int req = lk_qs_take();\n"
    assert s.count(old_take) == 1
    s = s.replace(old_take, "    int req = lk_qs_take(); { extern int lk_qst_retry(int); int rq = lk_qst_retry(0); if (!req) req = rq; }   /* LK_QSTATE v1: a save postponed by a running DMA */\n", 1)
    s = s.replace("static void lk_h_gloop(void) {\n", "int lk_qst_retry(int req);\nstatic void lk_h_gloop(void) {\n", 1)
    old_wipe = "void lk_qs_wipe(int fs) { uint32_t i;"
    assert s.count(old_wipe) == 1
    s = s.replace(old_wipe, "extern void lk_qst_wipe(int fs);   /* LK_QSTATE v1 */\nvoid lk_qs_wipe(int fs) { uint32_t i; lk_qst_wipe(fs);", 1)
    s = s.rstrip("\n") + "\n\n" + r'''
/* ---- LK_QSTATE v1: quick save as a real save state (tools/patch_savestate.py) ---- */
extern int lk_qst_vdp(uint8_t *b, int load), lk_qst_snd(uint8_t *b, int load), lk_qst_z80(uint8_t *b, int load);
extern void lk_qst_vdp_black(int n);
extern const char *lk_sram_file(void);
extern void lk_gaia_cancel(void);
#define LKQST_DEPTH 64
typedef struct {
    char magic[8]; uint32_t ver, rom_sum; int32_t fs, depth; uint32_t a7, stk[LKQST_DEPTH], exp[LKQST_DEPTH];
    int32_t sz_cpu, sz_vdp, sz_snd, sz_z80; long long frame;
} lkqst_hdr_t;
static int lk_qst_on(void) { const char *e = getenv("LANDSTALKER_QSTATE"); return !(e && *e == '0'); }
static int lk_qst_dbg(void) { return getenv("LANDSTALKER_QS_DEBUG") != NULL; }
int lk_qst_retry(int req) { static int pend, tries; if (req) { pend = req; if (++tries > 8) { pend = 0; tries = 0; } return 0; } req = pend; pend = 0; if (!req) tries = 0; return req; }
static uint32_t lk_qst_romsum(void) { uint32_t h = 2166136261u, a; for (a = 0x100; a < 0x200; a++) h = (h ^ bus_read8(a)) * 16777619u; return h; }   /* ROM header: version / region */
static int lk_qst_path(int fs, char *out, size_t n) {
    const char *d = getenv("LANDSTALKER_QSTATE_DIR"), *srm = lk_sram_file();
    if (d && *d) { snprintf(out, n, "%s/landstalker.qs%d", d, fs & 3); return 1; }
    if (!srm || !*srm) return 0;
    snprintf(out, n, "%s", srm);
    { char *dot = strrchr(out, '.'), *sl = strrchr(out, '/'), *bs = strrchr(out, '\\'); if (bs && (!sl || bs > sl)) sl = bs; if (dot && (!sl || dot > sl)) *dot = 0; }
    { size_t l = strlen(out); snprintf(out + l, n > l ? n - l : 0, ".qs%d", fs & 3); }
    return 1;
}
void lk_qst_wipe(int fs) { char pth[1100]; if (lk_qst_path(fs, pth, sizeof pth)) remove(pth); }
static void lk_qst_fill_hdr(lkqst_hdr_t *h, int fs) {
    int i; memset(h, 0, sizeof *h); memcpy(h->magic, "LKQSTATE", 8); h->ver = 1; h->rom_sum = lk_qst_romsum(); h->fs = fs & 3; h->depth = s_call_depth; h->a7 = g_m68k.a[7];
    for (i = 0; i < s_call_depth && i < LKQST_DEPTH; i++) { h->stk[i] = s_stack[i]; h->exp[i] = s_expect[i]; }
    h->sz_cpu = (int32_t)sizeof(M68kContext); h->sz_vdp = lk_qst_vdp(NULL, 0); h->sz_snd = lk_qst_snd(NULL, 0); h->sz_z80 = lk_qst_z80(NULL, 0); h->frame = platform_frame_number();
}
/* returns 1 saved, 0 not saved (off / no file name / write error: the old quick save still runs), -1 busy (DMA running, try at the next pass) */
int lk_qst_save(int fs) {
    lkqst_hdr_t h; char pth[1100], tmp[1110]; uint8_t *buf; size_t tot; FILE *f; int ok;
    if (!lk_qst_on() || !lk_qst_path(fs, pth, sizeof pth)) return 0;
    if (s_call_depth > LKQST_DEPTH) return 0;
    lk_qst_fill_hdr(&h, fs);
    tot = sizeof h + 0x10000 + (size_t)h.sz_cpu + (size_t)h.sz_vdp + (size_t)h.sz_snd + (size_t)h.sz_z80;
    buf = (uint8_t *)malloc(tot); if (!buf) return 0;
    { uint8_t *q = buf + sizeof h; memcpy(q, bus_get_ram(), 0x10000); q += 0x10000; memcpy(q, &g_m68k, sizeof g_m68k); q += h.sz_cpu;
      if (lk_qst_vdp(q, 0) < 0) { free(buf); if (lk_qst_dbg()) fprintf(stderr, "qstate: DMA running, save postponed\n"); return -1; } q += h.sz_vdp;
      lk_qst_snd(q, 0); q += h.sz_snd; lk_qst_z80(q, 0); }
    memcpy(buf, &h, sizeof h);
    snprintf(tmp, sizeof tmp, "%s.tmp", pth);
    f = fopen(tmp, "wb"); ok = f && fwrite(buf, 1, tot, f) == tot; if (f) ok = (fclose(f) == 0) && ok;
    free(buf);
    if (ok) { remove(pth); ok = rename(tmp, pth) == 0; } else remove(tmp);
    if (lk_qst_dbg()) fprintf(stderr, "qstate: frame %ld file slot %d: %s %s (%zu bytes, call depth %d, sp $%06X)\n", platform_frame_number(), fs & 3, ok ? "saved to" : "COULD NOT WRITE", pth, tot, s_call_depth, g_m68k.a[7] & 0xFFFFFF);
    return ok ? 1 : 0;
}
/* returns 1 = the state was loaded (the caller goes on with the GameLoop pass), 0 = none / not usable (the old quick load decides) */
int lk_qst_load(int fs) {
    lkqst_hdr_t h, c; char pth[1100]; FILE *f; uint8_t *buf; size_t tot; long sz; const char *why = NULL; int i;
    if (!lk_qst_on() || !lk_qst_path(fs, pth, sizeof pth)) return 0;
    f = fopen(pth, "rb"); if (!f) { if (lk_qst_dbg()) fprintf(stderr, "qstate: no state file %s\n", pth); return 0; }
    fseek(f, 0, SEEK_END); sz = ftell(f); fseek(f, 0, SEEK_SET);
    if (sz < (long)sizeof h || fread(&h, 1, sizeof h, f) != sizeof h) { fclose(f); why = "file too short"; goto refuse; }
    lk_qst_fill_hdr(&c, fs);
    if (memcmp(h.magic, "LKQSTATE", 8) || h.ver != 1) why = "not a state file of this version";
    else if (h.rom_sum != c.rom_sum) why = "made with another ROM";
    else if (h.sz_cpu != c.sz_cpu || h.sz_vdp != c.sz_vdp || h.sz_snd != c.sz_snd || h.sz_z80 != c.sz_z80) why = "made by another build (sizes differ)";
    else if (h.depth != c.depth || h.a7 != c.a7) why = "call stack differs (depth / stack pointer)";
    else for (i = 0; i < h.depth && i < LKQST_DEPTH; i++) if (h.stk[i] != c.stk[i] || h.exp[i] != c.exp[i]) { why = "call stack differs"; break; }
    tot = (size_t)h.sz_cpu + 0x10000 + (size_t)h.sz_vdp + (size_t)h.sz_snd + (size_t)h.sz_z80;
    if (!why && (size_t)sz != sizeof h + tot) why = "file size wrong";
    if (why) { fclose(f); goto refuse; }
    buf = (uint8_t *)malloc(tot); if (!buf) { fclose(f); return 0; }
    if (fread(buf, 1, tot, f) != tot) { fclose(f); free(buf); why = "read error"; goto refuse; }
    fclose(f);
    lk_osd_say("QUICKLOAD");
    lk_gaia_cancel();
    { M68kContext sv = g_m68k; lk_call(0x0009A8u); g_m68k = sv; }   /* FadeToBlack: the current picture goes dark (frames run) */
    {   /* the whole machine back (timing stays) */
        uint8_t *q = buf; M68kContext cur = g_m68k;
        memcpy(bus_get_ram(), q, 0x10000); q += 0x10000;
        memcpy(&g_m68k, q, sizeof g_m68k); g_m68k.cycles = cur.cycles; g_m68k.target_cycles = cur.target_cycles; q += h.sz_cpu;
        lk_qst_vdp(q, 1); q += h.sz_vdp;
        lk_qst_snd(q, 1); q += h.sz_snd;
        lk_qst_z80(q, 1);
    }
    free(buf);
    { extern void lk_clk_resync(const char *); lk_clk_resync("quick state load"); }
    { extern void lk_o_qstate_reset(void); lk_o_qstate_reset(); }   /* the own renderer loads the restored room at once */
    {   /* fade in like a room change: the game's FadeInFromDarkness $008EB4 (colours 0..57; the status bar colours 58..63 stay; the renderer knows it as the
           map fading in) towards the SAVED palette: base palette (FF0080) = the saved active one (FF0ED0), everything put back after it, also the HInt line
           shadow g_VDPReg10_HIntLine $FF0FC4 (the fade writes line 184) */
        uint16_t act[64], base[64], dk[3], hl = bus_read16(0xFF0FC4u); M68kContext sv = g_m68k;
        for (i = 0; i < 64; i++) { act[i] = bus_read16(0xFF0ED0u + 2u * (uint32_t)i); base[i] = bus_read16(0xFF0080u + 2u * (uint32_t)i); }
        for (i = 0; i < 3; i++) dk[i] = bus_read16(0xFF0F50u + 2u * (uint32_t)i);
        for (i = 0; i < 64; i++) { bus_write16(0xFF0080u + 2u * (uint32_t)i, act[i]); if (i < 0x3A) bus_write16(0xFF0ED0u + 2u * (uint32_t)i, 0); }
        lk_qst_vdp_black(0x3A);
        lk_call(0x008EB4u);   /* FadeInFromDarkness */
        g_m68k = sv;
        for (i = 0; i < 64; i++) { bus_write16(0xFF0080u + 2u * (uint32_t)i, base[i]); bus_write16(0xFF0ED0u + 2u * (uint32_t)i, act[i]); }
        for (i = 0; i < 3; i++) bus_write16(0xFF0F50u + 2u * (uint32_t)i, dk[i]);
        if (bus_read16(0xFF0FC4u) != hl) { bus_write16(0xFF0FC4u, hl); if ((hl & 0xFF00u) == 0x8A00u) bus_write16(0xC00004u, hl); }
    }
    if (lk_qst_dbg()) fprintf(stderr, "qstate: frame %ld file slot %d: loaded %s (saved at frame %lld)\n", platform_frame_number(), fs & 3, pth, h.frame);
    return 1;
refuse:
    if (lk_qst_dbg()) fprintf(stderr, "qstate: frame %ld: state %s not used: %s -> old quick load\n", platform_frame_number(), pth, why);
    return 0;
}
'''
    open(p, "w").write(s)
    print("func_table.c patched:", VER)
