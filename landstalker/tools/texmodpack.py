#!/usr/bin/env python3
"""texmodpack.py OUT_LANG [MODS_DIR [ROM]]  -- TEXTURE MODS, the collect step (HANDOFF NEXT -429; user 2026-12-13 'direkt mit dem Einbau anfangen').
Reads every painted texture template under <mods>/textures/ (any sub folder, one folder per mod) and writes OUT_LANG/texmods.dat for the game
(tools/patch_texmod.py reads it at the first room; tools/modlayer.py sync runs this at every start).  No template painted = the file is removed
(the game is bit exact then).

MATERIAL MODS (2026-12-13, HANDOFF 0a686): a folder with material.json {"materials": [{"picture": "dirt.png", "surface": "dirt", "scale": 4, "contrast": 0.8}]}
(surface from tools/texsurfaces.json; advanced: "lists" + "colours" [+ "specks"] instead) -> tools/texmaterial.py paints every block of that surface from
the one seamless picture (needs the ROM argument); painted sheets in the same folder win over its materials.
Templates understood now: LIST SHEETS <key>.png (tools/texmod.py: key g<group 2 hex>p = primary block list, g<group>s<0..7> = secondary list;
16 blocks of 16 x 16 per row, block index = row * 16 + column), painted at 1x, 2x or 4x (width 256 / 512 / 1024).  Editor piece templates
(HANDOFF -429) are cut from the same lists and resolve to the same (key, index) entries, so the game side does not change for them.
Rules: alpha 0 keeps the original pixel; a block that is fully transparent is not replaced.  Two mods painting the same block: the folder
that sorts LAST wins (a line names the overlap).  <mods>/switches.json "textures": false = the pack is written with the OFF flag (the game starts with texture mods off; the Mod Workshop's Mods page switches them on / off at once).

texmods.dat (little endian): 'LKTX' u8 version 2, u8 flags (bit 0 = switched off), 2 bytes 0, u32 count, then count entries sorted by key:
  u8 group, u8 list (0xFF = primary, 0..7 = secondary), u16 block index, u8 scale N (1 / 2 / 4), u8 flags (1 = ground layer only, 2 = tint to the
  room's palette), u16 colour mask (palette colours of the surface), 13 x u16 reference palette (room colours 2..14, Mega Drive words), 2 bytes 0,
  then 16N x 16N x RGBA bytes (row by row).  Version 1 (no flags / mask / palette) is still read by the game.
SAFETY (files come from mods): only .png files inside <mods>/textures (real paths, no links that lead out), at most 32 MB per file and 4096 pixels
per side, 8 bit RGB / RGBA / grey / palette PNGs (others are skipped with a message); nothing else is read."""
import os, re, struct, sys, zlib

KEY = re.compile(r'^g([0-9A-Fa-f]{2})(p|s([0-7]))$')
MAXSIZE = 32 << 20


def png_read(path):
    """-> (w, h, RGBA bytes) or raises ValueError (8 bit, not interlaced; colour types 0 / 2 / 3 / 4 / 6, tRNS for 2 / 3)"""
    w, h, ct, out, plte, trns = png_decode(path)
    return w, h, png_rgba(w, h, ct, out, plte, trns)


def png_decode(path):
    """-> (w, h, colour type, unfiltered pixel bytes, PLTE, tRNS) or raises ValueError (also used by tools/animmodpack.py: palette indices of type 3)"""
    d = open(path, 'rb').read()
    if d[:8] != b'\x89PNG\r\n\x1a\n': raise ValueError('not a PNG')
    pos = 8; idat = []; plte = b''; trns = b''; w = h = 0; bd = ct = il = 0
    while pos + 8 <= len(d):
        n, t = struct.unpack('>I4s', d[pos:pos + 8]); c = d[pos + 8:pos + 8 + n]; pos += 12 + n
        if t == b'IHDR': w, h, bd, ct, _, _, il = struct.unpack('>IIBBBBB', c)
        elif t == b'PLTE': plte = c
        elif t == b'tRNS': trns = c
        elif t == b'IDAT': idat.append(c)
        elif t == b'IEND': break
    low = ct == 3 and bd in (1, 2, 4)   # palette PNGs with 2 / 4 / 16 colours (2026-12-17: the animation sheets are 4 bit), unpacked to one byte per pixel below
    if (bd != 8 and not low) or il or ct not in (0, 2, 3, 4, 6): raise ValueError('only 8 bit (palette: 1..8 bit), not interlaced PNGs (this one: %d bit, type %d, interlace %d)' % (bd, ct, il))
    if not (0 < w <= 4096 and 0 < h <= 4096): raise ValueError('size %d x %d' % (w, h))
    bpp = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ct]; st = (w * bd + 7) // 8 if low else w * bpp
    raw = zlib.decompress(b''.join(idat))
    if len(raw) < h * (st + 1): raise ValueError('picture data too short')
    out = bytearray(h * st); prev = bytearray(st)
    for y in range(h):
        f = raw[y * (st + 1)]; line = bytearray(raw[y * (st + 1) + 1:(y + 1) * (st + 1)])
        if f == 1:
            for i in range(bpp, st): line[i] = (line[i] + line[i - bpp]) & 255
        elif f == 2:
            for i in range(st): line[i] = (line[i] + prev[i]) & 255
        elif f == 3:
            for i in range(st): line[i] = (line[i] + ((line[i - bpp] if i >= bpp else 0) + prev[i]) // 2) & 255
        elif f == 4:
            for i in range(st):
                a = line[i - bpp] if i >= bpp else 0; b = prev[i]; c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        elif f != 0: raise ValueError('bad filter %d' % f)
        out[y * st:(y + 1) * st] = line; prev = line
    if low:
        px = bytearray(w * h); per = 8 // bd; m = (1 << bd) - 1
        for y in range(h):
            for x in range(w): px[y * w + x] = (out[y * st + x // per] >> (8 - bd * (x % per + 1))) & m
        out = px
    return w, h, ct, bytes(out), plte, trns


def png_rgba(w, h, ct, out, plte, trns):
    """the decoded pixels of png_decode as RGBA bytes"""
    if ct == 6: return bytes(out)
    rgba = bytearray(w * h * 4)
    if ct == 2:
        tk = struct.unpack('>HHH', trns) if len(trns) == 6 else None
        for i in range(w * h):
            r, g, b = out[3 * i:3 * i + 3]; rgba[4 * i:4 * i + 4] = bytes((r, g, b, 0 if tk and (r, g, b) == tk else 255))
    elif ct == 0:
        for i in range(w * h): v = out[i]; rgba[4 * i:4 * i + 4] = bytes((v, v, v, 255))
    elif ct == 4:
        for i in range(w * h): v, a = out[2 * i:2 * i + 2]; rgba[4 * i:4 * i + 4] = bytes((v, v, v, a))
    else:
        for i in range(w * h):
            k = out[i]; r, g, b = plte[3 * k:3 * k + 3] if 3 * k + 3 <= len(plte) else (0, 0, 0)
            rgba[4 * i:4 * i + 4] = bytes((r, g, b, trns[k] if k < len(trns) else 255))
    return bytes(rgba)


def material_jobs(path, root, real):
    """the jobs of one material.json: [(picture path, list keys, colours, specks, scale, contrast)] (bad entries: a line, skipped)"""
    import json
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import texmaterial
    try: d = json.load(open(path, encoding='utf-8-sig'))
    except (OSError, ValueError) as e: print('texmodpack: %s unreadable (%s)' % (path, e)); return []
    jobs = []; sf = texmaterial.surfaces()
    for k, e in enumerate(d.get('materials', []) if isinstance(d, dict) else []):
        if not isinstance(e, dict) or not isinstance(e.get('picture'), str): print('texmodpack: %s entry %d: no "picture"' % (path, k + 1)); continue
        pic = os.path.realpath(os.path.join(os.path.dirname(path), e['picture']))
        if not pic.startswith(real + os.sep) or not os.path.isfile(pic) or os.path.getsize(pic) > MAXSIZE: print('texmodpack: %s entry %d: picture %s missing, too large or outside the textures folder' % (path, k + 1, e['picture'])); continue
        N = e.get('scale', 4); N = N if N in (1, 2, 4) else 4; con = e.get('contrast', 0.8); con = con if isinstance(con, (int, float)) and 0 <= con <= 3 else 0.8
        if isinstance(e.get('surface'), str):
            if e['surface'] not in sf: print('texmodpack: %s entry %d: surface "%s" unknown (known: %s)' % (path, k + 1, e['surface'], ', '.join(sorted(sf)))); continue
            for q in sf[e['surface']]: jobs.append((pic, q['lists'], q['colours'], q.get('specks', []), N, con))
        elif isinstance(e.get('lists'), list) and isinstance(e.get('colours'), list):   # advanced: own block lists and colours
            jobs.append((pic, [str(v) for v in e['lists']], [int(v) for v in e['colours']], [int(v) for v in e.get('specks', [])], N, con))
        else: print('texmodpack: %s entry %d: needs "surface" (or "lists" + "colours")' % (path, k + 1))
    return jobs


def collect(mods, rom=None):
    """{(group, list, index): (scale, RGBA bytes, source)} from <mods>/textures: per folder (sorted; a later folder wins an overlap) its
    MATERIAL MODS first (material.json -> tools/texmaterial.py, needs the ROM), then its painted sheets (they win over its materials)"""
    root = os.path.join(mods, 'textures'); real = os.path.realpath(root); got = {}
    if not os.path.isdir(root): return got
    items = []; proot = os.path.join(root, 'pieces')   # PAINTED PIECES: <mods>/textures/pieces/** only (user 2026-12-13: materials/ for surfaces, pieces/ for single parts, figures later in their own folder)
    for dp, dn, fn in os.walk(proot):
        dn.sort()
        for f in fn:
            if f.lower() == 'material.json': items.append((dp, 0, os.path.join(dp, f)))
            elif f.lower().endswith('.png') and KEY.match(f[:-4]): items.append((dp, 1, os.path.join(dp, f)))
    L = None
    if rom is not None:   # the MATERIALS FOLDER (<mods>/textures/materials/<surface>.png, tools/texmatfolder.py): first, every other folder wins over it
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import texmatfolder, texmaterial, texmod
        L = texmod.lists(rom); sf = texmatfolder.surf_cache or texmaterial.surfaces()   # (hand-measured + the room editor's grounds)
        strength = {}
        for s, pic, con in texmatfolder.jobs_cache:
            try: picture = png_read(pic)
            except (ValueError, zlib.error, struct.error, OSError) as e: print('texmodpack: materials/%s.png: %s (skipped; 8 bit PNG needed)' % (s, e)); continue
            for q in sf.get(s, []):
                res = texmaterial.paint(rom, picture, q['lists'], q['colours'], q.get('specks', []), 4, q.get('contrast', con) if con == 0.8 else con, L, log=lambda t: print(t.replace('texmaterial:', 'texmodpack: material ' + s + ':', 1)), min_share=q.get('min_share', 0.0), palette_room=q.get('palette_room'), exclude=q.get('exclude'), edge_shadow=q.get('edge_shadow', True), include=q.get('include'), shading=q.get('shading', 0.8), crop=q.get('crop', 256), shade_r=q.get('shade_r', 2))
                for key, blocks in res.items():
                    m = KEY.match(key); grp = int(m.group(1), 16); lst = 0xFF if m.group(2) == 'p' else int(m.group(3))
                    for idx, (n, blk, cm, rp, sb) in blocks.items():
                        k = (grp, lst, idx); fl = (1 if q.get('ground_only', True) else 0) | 2   # flags 1 = ground layer only (texsurfaces 'ground_only', default true), 2 = tint to the room's palette
                        if idx in (q.get('include') or {}).get(key, ()): fl &= 2   # measured pieces of the surface that also lie on the front layer (grass ledges)
                        if k in strength and got[k][0] == n:   # a second material in the same block (dirt meets grass): per fine pixel the stronger surface
                            ob = bytearray(got[k][1]); os_ = bytearray(strength[k])
                            for j in range(len(sb)):
                                if blk[4 * j + 3] and (not ob[4 * j + 3] or sb[j] > os_[j]): ob[4 * j:4 * j + 4] = blk[4 * j:4 * j + 4]; os_[j] = sb[j]
                            got[k] = (n, bytes(ob), got[k][2], got[k][3] & fl, got[k][4] | cm, got[k][5]); strength[k] = bytes(os_)
                        else: got[k] = (n, blk, pic, fl, cm, rp); strength[k] = sb
    for _, kind, p in sorted(items):
        if kind == 0:
            if rom is None: print('texmodpack: %s: material mods need the ROM (skipped)' % p); continue
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import texmaterial, texmod
            if L is None: L = texmod.lists(rom)
            for pic, keys, cc, sc, N, con in material_jobs(p, root, real):
                try: picture = png_read(pic)
                except (ValueError, zlib.error, struct.error, OSError) as e: print('texmodpack: %s: %s (skipped; material pictures: 8 bit PNG)' % (pic, e)); continue
                res = texmaterial.paint(rom, picture, keys, cc, sc, N, con, L, log=lambda t: print(t.replace('texmaterial:', 'texmodpack: material', 1)))
                for key, blocks in res.items():
                    m = KEY.match(key); grp = int(m.group(1), 16); lst = 0xFF if m.group(2) == 'p' else int(m.group(3))
                    for idx, (n, blk, cm, rp, _sb) in blocks.items(): got[(grp, lst, idx)] = (n, blk, pic, 3, cm, rp)   # flags 1 = ground layer only, 2 = tint to the room's palette
                print('texmodpack: %s: material %s' % (os.path.relpath(p, root), os.path.basename(pic)))
            continue
        rp = os.path.realpath(p)
        if not rp.startswith(real + os.sep): print('texmodpack: %s leads outside the textures folder (skipped)' % p); continue
        if os.path.getsize(rp) > MAXSIZE: print('texmodpack: %s is larger than 32 MB (skipped)' % p); continue
        m = KEY.match(os.path.basename(p)[:-4]); grp = int(m.group(1), 16); lst = 0xFF if m.group(2) == 'p' else int(m.group(3))
        try: w, h, px = png_read(rp)
        except (ValueError, zlib.error, struct.error, OSError) as e: print('texmodpack: %s: %s (skipped)' % (p, e)); continue
        N = w // 256
        if w % 256 or N not in (1, 2, 4) or h % (16 * N): print('texmodpack: %s: size %d x %d, expected the template size at 1x, 2x or 4x (width 256 / 512 / 1024, height a multiple of 16 / 32 / 64) (skipped)' % (p, w, h)); continue
        B = 16 * N; n = 0
        for idx in range((h // B) * 16):
            bx, by = (idx % 16) * B, (idx // 16) * B
            blk = b''.join(px[((by + y) * w + bx) * 4:((by + y) * w + bx + B) * 4] for y in range(B))
            if not any(blk[3::4]): continue
            k = (grp, lst, idx)
            if k in got and os.path.dirname(got[k][2]) != os.path.dirname(p): print('texmodpack: block %d of %s is painted in %s and %s: %s wins' % (idx, os.path.basename(p), got[k][2], p, p))
            got[k] = (N, blk, p, 0, 0, None); n += 1
        print('texmodpack: %s: %d blocks at %dx' % (os.path.relpath(p, root), n, N))
    return got


def main():
    if len(sys.argv) < 2: print(__doc__); sys.exit(1)
    out = os.path.join(sys.argv[1], 'texmods.dat')
    rom = open(sys.argv[3], 'rb').read() if len(sys.argv) > 3 and os.path.isfile(sys.argv[3]) else None   # the ROM (material mods)
    if len(sys.argv) > 2: mods = sys.argv[2]
    else:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import modlayer; mods = modlayer.mods_dir()
    on = True
    try:
        import json; on = json.load(open(os.path.join(mods, 'switches.json'), encoding='utf-8-sig')).get('textures', True) is not False
    except (OSError, ValueError, AttributeError): pass
    try:   # the pieces folder and its README (English; the materials README is in the game language)
        pd = os.path.join(mods, 'textures', 'pieces'); os.makedirs(pd, exist_ok=True); rp = os.path.join(pd, 'README.txt')
        txt = ("PIECES - painted single parts (a house, a sign, stairs ...)\n\nPainted block sheets <key>.png (made from your ROM by tools/texmod.py) go here, in a folder of your own,\n"
               "e.g. pieces/my_house/g07p.png. Paint over the sheet at 1x, 2x or 4x size; transparent pixels keep the original. Pieces win over materials.\n"
               "Surfaces (dirt, grass ...) are easier in ../materials: one picture per surface.\n")
        if not os.path.isfile(rp) or open(rp, encoding='utf-8').read() != txt: open(rp, 'w', encoding='utf-8').write(txt)
    except OSError: pass
    if rom is not None:   # the materials folder: materials.json / README.txt / previews every start (texmatfolder)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import texmatfolder
        try: texmatfolder.jobs_cache = texmatfolder.refresh(rom, mods)
        except Exception as e: print('texmodpack: materials folder: %s' % e); texmatfolder.jobs_cache = []
    stamp = out + '.stamp'; root = os.path.join(mods, 'textures'); sig = ['on' if on else 'off']
    if on and os.path.isdir(root):
        for dp, dn, fn in os.walk(root):
            dn.sort()
            for f in sorted(fn):
                if (f.lower().endswith('.png') and '_templates' not in dp) or f.lower() in ('material.json', 'materials.json'):   # (the templates the game writes itself are no input)
                    st = os.stat(os.path.join(dp, f)); sig.append('%s %d %d' % (os.path.join(dp, f), st.st_size, int(st.st_mtime)))
    if rom is not None: sig.append('rom %d' % len(rom))
    for t in ('texmaterial.py', 'texsurfaces.json', 'texmodpack.py', 'texmatfolder.py'):   # a new tool / surface table paints again
        try: sig.append('%s %d' % (t, int(os.path.getmtime(os.path.join(os.path.dirname(os.path.abspath(__file__)), t)))))
        except OSError: pass
    sig = '\n'.join(sig)
    try:
        if open(stamp, encoding='utf-8').read() == sig and (os.path.isfile(out) or len(sig.split('\n')) == 1): return
    except OSError: pass
    got = collect(mods, rom)
    if not got:
        if os.path.isfile(out): os.remove(out); print('texmodpack: no texture mods (%s removed)' % out)
    else:
        os.makedirs(sys.argv[1], exist_ok=True); tmp = out + '.tmp'
        with open(tmp, 'wb') as f:
            f.write(b'LKTX' + struct.pack('<BBxxI', 2, 0 if on else 1, len(got)))
            for k in sorted(got):
                N, blk, _, fl, cm, rp = got[k]; f.write(struct.pack('<BBHBBH', k[0], k[1], k[2], N, fl, cm)); f.write(struct.pack('<13H2x', *(rp or [0] * 13))); f.write(blk)
        os.replace(tmp, out); print('texmodpack: %d replaced blocks -> %s%s' % (len(got), out, '' if on else ' (switched off in the Mod Workshop)'))
    os.makedirs(sys.argv[1], exist_ok=True)
    with open(stamp, 'w', encoding='utf-8') as f: f.write(sig)


if __name__ == '__main__': main()
