#!/usr/bin/env python3
"""texmatfolder.py: the MATERIALS FOLDER of texture mods (user 2026-12-13: the modder must not have to know names, scales or JSON; one folder,
the file name says the surface, English names; HANDOFF 0a687).  Called by tools/texmodpack.py at every start:
    <mods>/textures/materials/<surface>.png      a seamless top-down picture of that surface (dirt.png, grass.png ...), any size, 8 bit PNG
    <mods>/textures/materials/materials.json     WRITTEN BY THE GAME: every known surface (tools/texsurfaces.json) with 'picture found', where it
                                                 is used and its settings; a player may change "contrast" (0..3) or "on" (true / false): kept
    <mods>/textures/materials/_preview/<surface>.png   WRITTEN BY THE GAME: a piece of a real room, the surface bright, the rest dimmed
    <mods>/textures/materials/README.txt         WRITTEN BY THE GAME in the game language (~/.landstalker_lang or LANDSTALKER_LANG)
Materials are always painted at 4x (full HD detail).  Previews are rendered from the player's ROM (never shipped, never committed).
    python3 texmatfolder.py ROM MODS     refresh the folder by hand (prints what it did)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

jobs_cache = []   # set by texmodpack (refresh result of this start)
README = {
 'en': ("MATERIALS - texture mods from one picture per surface\n\n"
        "Put a seamless picture of a surface, seen straight from above, into this folder and name it after the surface (list below),\n"
        "e.g. dirt.png. At the next start the game paints every place of that surface with it, in full HD detail, with fine new edges.\n"
        "The pictures in _preview show what each surface is. materials.json is written by the game; you may change \"contrast\"\n"
        "(how much of the picture's own light / dark stays, 0.8 = default) or \"on\" (false = this material is not used).\n"
        "Pictures: PNG, 8 bit (RGB or RGBA), any size (1024 x 1024 works well). All texture mods: Mod Workshop > Mods > Textures on / off.\n\nSurfaces:\n"),
 'de': ("MATERIALIEN - Textur-Mods aus einem Bild pro Oberflaeche\n\n"
        "Lege ein nahtloses Bild einer Oberflaeche, genau von oben gesehen, in diesen Ordner und benenne es nach der Oberflaeche (Liste unten),\n"
        "z. B. dirt.png. Beim naechsten Start malt das Spiel jede Stelle dieser Oberflaeche damit, in voller HD-Schaerfe, mit feinen neuen Raendern.\n"
        "Die Bilder in _preview zeigen, was jede Oberflaeche ist. materials.json schreibt das Spiel; du darfst \"contrast\" aendern\n"
        "(wie viel vom Hell / Dunkel des Bildes bleibt, 0.8 = Standard) oder \"on\" (false = dieses Material wird nicht benutzt).\n"
        "Bilder: PNG, 8 Bit (RGB oder RGBA), beliebige Groesse (1024 x 1024 ist gut). Alle Textur-Mods: Mod-Workshop > Mods > Textures an / aus.\n\nOberflaechen:\n"),
 'fr': ("MATERIAUX - mods de textures a partir d'une image par surface\n\n"
        "Placez dans ce dossier une image sans raccord d'une surface, vue du dessus, nommee comme la surface (liste ci-dessous), p. ex. dirt.png.\n"
        "Au prochain demarrage, le jeu peint chaque endroit de cette surface avec elle, en pleine definition HD, avec de nouveaux bords fins.\n"
        "Les images de _preview montrent chaque surface. materials.json est ecrit par le jeu ; vous pouvez changer \"contrast\" (0.8 par defaut) ou \"on\".\n"
        "Images : PNG 8 bits, toute taille. Tous les mods de textures : Mod Workshop > Mods > Textures.\n\nSurfaces :\n"),
 'es': ("MATERIALES - mods de texturas con una imagen por superficie\n\n"
        "Pon en esta carpeta una imagen sin costuras de una superficie, vista desde arriba, con el nombre de la superficie (lista abajo), p. ej. dirt.png.\n"
        "En el siguiente inicio el juego pinta cada lugar de esa superficie con ella, en HD completo, con bordes nuevos y finos.\n"
        "Las imagenes de _preview muestran cada superficie. materials.json lo escribe el juego; puedes cambiar \"contrast\" (0.8 por defecto) u \"on\".\n"
        "Imagenes: PNG de 8 bits, cualquier tamano. Todos los mods de texturas: Mod Workshop > Mods > Textures.\n\nSuperficies:\n"),
 'it': ("MATERIALI - mod di texture da un'immagine per superficie\n\n"
        "Metti in questa cartella un'immagine senza giunture di una superficie, vista dall'alto, col nome della superficie (elenco sotto), es. dirt.png.\n"
        "Al prossimo avvio il gioco dipinge ogni punto di quella superficie con essa, in pieno HD, con bordi nuovi e fini.\n"
        "Le immagini in _preview mostrano ogni superficie. materials.json lo scrive il gioco; puoi cambiare \"contrast\" (0.8 predefinito) o \"on\".\n"
        "Immagini: PNG a 8 bit, qualsiasi dimensione. Tutte le mod di texture: Mod Workshop > Mods > Textures.\n\nSuperfici:\n"),
 'ru': ("МАТЕРИАЛЫ - текстурные моды из одной картинки на поверхность\n\n"
        "Положите в эту папку бесшовную картинку поверхности, вид строго сверху, с именем поверхности (список ниже), напр. dirt.png.\n"
        "При следующем запуске игра раскрасит ею каждое место этой поверхности в полном HD, с новыми тонкими краями.\n"
        "Картинки в _preview показывают каждую поверхность. materials.json пишет игра; можно менять \"contrast\" (0.8 по умолчанию) или \"on\".\n"
        "Картинки: PNG 8 бит, любой размер. Все текстурные моды: Mod Workshop > Mods > Textures.\n\nПоверхности:\n"),
 'uk': ("МАТЕРІАЛИ - текстурні моди з однієї картинки на поверхню\n\n"
        "Покладіть у цю папку безшовну картинку поверхні, вид згори, з назвою поверхні (список нижче), напр. dirt.png.\n"
        "Під час наступного запуску гра розфарбує нею кожне місце цієї поверхні в повному HD, з новими тонкими краями.\n"
        "Картинки в _preview показують кожну поверхню. materials.json пише гра; можна змінити \"contrast\" (0.8 типово) або \"on\".\n"
        "Картинки: PNG 8 біт, будь-який розмір. Усі текстурні моди: Mod Workshop > Mods > Textures.\n\nПоверхні:\n"),
 'ko': ("재질 - 표면마다 그림 한 장으로 만드는 텍스처 모드\n\n"
        "표면을 바로 위에서 본 이음매 없는 그림을 이 폴더에 넣고 표면 이름으로 저장하세요 (아래 목록), 예: dirt.png.\n"
        "다음 실행 때 게임이 그 표면의 모든 곳을 이 그림으로 칠합니다 (완전한 HD, 새 가장자리).\n"
        "_preview 의 그림이 각 표면을 보여 줍니다. materials.json 은 게임이 씁니다. \"contrast\" (기본 0.8) 나 \"on\" 은 바꿔도 됩니다.\n"
        "그림: PNG 8비트, 크기 자유. 모든 텍스처 모드: Mod Workshop > Mods > Textures.\n\n표면:\n"),
 'ja': ("ざいしつ - ひょうめん ひとつに え 1まいの テクスチャ モッド\n\n"
        "ひょうめんを まうえから みた つなぎめの ない え を この フォルダに いれ、ひょうめんの なまえ (したの リスト) に して ください。れい: dirt.png\n"
        "つぎの きどうで ゲームが その ひょうめんの すべての ばしょを その え で ぬります (HD、あたらしい ふち)。\n"
        "_preview の え が かく ひょうめんを しめします。materials.json は ゲームが かきます。\"contrast\" (0.8) と \"on\" は かえて よいです。\n"
        "え: PNG 8ビット、おおきさ じゆう。すべての テクスチャ モッド: Mod Workshop > Mods > Textures\n\nひょうめん:\n"),
}


def game_lang():
    c = os.environ.get('LANDSTALKER_LANG', '')
    if not c:
        try: c = open(os.path.join(os.path.expanduser('~'), '.landstalker_lang'), encoding='utf-8').read().strip()
        except OSError: c = 'en'
    c = c.split('_')[0].lower()
    return c if c in README else 'en'


def where(rom, lists, L, names):
    """the areas (room names without their numbers) that use the lists, most used first"""
    import re, collections
    cnt = collections.Counter(); rooms = set(); other = 0
    for k in lists:
        for r in L.get(k, {}).get('rooms', []):
            if r in rooms: continue
            rooms.add(r); n = names.get(r, '')
            if not n or n.upper() == 'ROOM': other += 1; continue
            n = re.sub(r'_\d+$', '', n).replace('_', ' ').title(); cnt[n] += 1
    out = [n for n, _ in cnt.most_common(10)]
    if other or len(cnt) > 10: out.append('+ %d more rooms' % (other + sum(c for n, c in cnt.most_common()[10:])))
    return out


def preview(rom, room, colours, specks, path, min_share=0.0, max_group=12, size=(320, 200), S=2, maskview=False, layers=('BG', 'FG'), exclude=None):
    """a piece of the room (both layers), the surface's pixels bright, the rest dimmed to 30 %, at 2x -> PNG"""
    import romgfx, romrender, romroom, texmod, texmaterial
    masks = {}
    arr = romroom.arrays(romroom.decode(rom, room)); g = romgfx.room_gfx(rom, room); tc = romrender.tile_cache(g['tiles']); B = g['blocks']
    prgb = [romrender.md_to_rgb(c) for c in [0, 0x0CCC] + g['pal0'] + [0]]
    pix = {}
    for lay in layers:   # FG over BG (priority ignored: a preview)
        for (x, y), v in arr[lay].items():
            b = v & 0x3FF
            if not b or b >= len(B): continue
            ox, oy = 8 * (2 * (x - y) + (148 if lay == 'BG' else 146)), 8 * (x + y)
            m = masks.get(b)
            if m is None and exclude:   # a block measured as no surface
                ek, ei = ('g%02Xp' % g['entry'][4], b) if b < g['primary'] else ('g%02Xs%d' % (g['entry'][4], g['entry'][7] >> 5), b - g['primary'])
                if ei in exclude.get(ek, ()): m = masks[b] = [[0.0] * 16 for _ in range(16)]
            if m is None:   # the same surface test as the painting (tools/texmaterial.py surface_mask, >= 24 pixels)
                idx = [[0] * 16 for _ in range(16)]; l0 = [[False] * 16 for _ in range(16)]
                for k in range(4):
                    w = B[b][k]; p = tc(w & 0x7FF, (w >> 11) & 1, (w >> 12) & 1)
                    for yy in range(8):
                        for xx in range(8): idx[8 * (k >> 1) + yy][8 * (k & 1) + xx] = p[yy][xx]; l0[8 * (k >> 1) + yy][8 * (k & 1) + xx] = ((w >> 13) & 3) == 0
                m = texmaterial.surface_mask(idx, l0, set(colours), set(specks), max_group); m = m if texmaterial.is_surface(idx, m, min_share) else [[0.0] * 16 for _ in range(16)]; masks[b] = m
            for k in range(4):
                w = B[b][k]; p = tc(w & 0x7FF, (w >> 11) & 1, (w >> 12) & 1); line0 = ((w >> 13) & 3) == 0
                for yy in range(8):
                    for xx in range(8):
                        ci = p[yy][xx]
                        if ci: pix[(ox + 8 * (k & 1) + xx, oy + 8 * (k >> 1) + yy)] = (prgb[ci] if line0 else (90, 90, 90), m[8 * (k >> 1) + yy][8 * (k & 1) + xx] > 0)
    hits = [q for q, (c, s) in pix.items() if s]
    if not hits: return False
    cx = sorted(q[0] for q in hits)[len(hits) // 2]; cy = sorted(q[1] for q in hits)[len(hits) // 2]
    W, H = size; x0, y0 = cx - W // 2, cy - H // 2; px = bytearray(W * S * H * S * 4)
    for y in range(H):
        for x in range(W):
            c, s = pix.get((x0 + x, y0 + y), ((0, 0, 0), False))
            if maskview: c = (255, 255, 255) if s else tuple(int(q * 0.3) for q in c)   # (test aid: the surface white)
            elif not s: c = tuple(int(q * 0.3) for q in c)
            for dy in range(S):
                o = ((y * S + dy) * W * S + x * S) * 4
                for dx in range(S): px[o + 4 * dx:o + 4 * dx + 4] = bytes((c[0], c[1], c[2], 255))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True); texmod.png_rgba(path, W * S, H * S, px); return True


def refresh(rom, mods, log=print):
    """write materials.json / README.txt / _preview of <mods>/textures/materials; -> [(surface, picture path, contrast)] of the materials to paint"""
    import texmaterial, texmod
    d = os.path.join(mods, 'textures', 'materials'); os.makedirs(d, exist_ok=True)
    sf = texmaterial.surfaces(); jp = os.path.join(d, 'materials.json'); old = {}
    try: old = json.load(open(jp, encoding='utf-8-sig')).get('materials', {})
    except (OSError, ValueError, AttributeError): pass
    L = texmod.lists(rom) if rom else {}; names = texmod.room_names(); out = {}; jobs = []
    for s in sorted(sf):
        o = old.get(s, {}) if isinstance(old.get(s), dict) else {}
        con = o.get('contrast', 0.8); con = con if isinstance(con, (int, float)) and 0 <= con <= 3 else 0.8
        on = o.get('on', True) is not False
        pic = os.path.join(d, s + '.png'); found = os.path.isfile(pic)
        if found and (not os.path.realpath(pic).startswith(os.path.realpath(d) + os.sep) or os.path.getsize(pic) > (32 << 20)):   # own-folder rule + size limit (as the pieces)
            log('texmodpack: materials/%s.png is larger than 32 MB or leads outside the folder (skipped)' % s); found = False
        lists = sorted(set(k for e in sf[s] for k in e['lists']))
        prev = os.path.join(d, '_preview', s + '.png')
        if rom and not os.path.isfile(prev):
            e0 = next((e for e in sf[s] if e.get('preview_room') is not None), None); room = e0['preview_room'] if e0 else None
            if room is not None and preview(rom, room, e0['colours'], e0.get('specks', []), prev, e0.get('min_share', 0.0), layers=('BG',) if e0.get('ground_only', True) else ('BG', 'FG'), exclude=e0.get('exclude')): log('texmodpack: preview %s written' % os.path.relpath(prev, mods))
        out[s] = {"picture": s + '.png', "picture found": found, "on": on, "contrast": con, "used in": where(rom, lists, L, names) if rom else [], "preview": "_preview/" + s + ".png"}
        if found and on: jobs.append((s, pic, con))
    txt = json.dumps({"_about": "Written by the game at every start (tools/texmatfolder.py). Put <surface>.png next to this file; you may change \"contrast\" and \"on\".", "materials": out}, ensure_ascii=False, indent=1) + "\n"
    try:
        if not os.path.isfile(jp) or open(jp, encoding='utf-8').read() != txt: open(jp, 'w', encoding='utf-8').write(txt)
    except OSError: pass
    lang = game_lang(); rd = README[lang] + ''.join('  %-10s %s\n' % (s + '.png', ', '.join(out[s]['used in'][:6])) for s in sorted(out))
    rp = os.path.join(d, 'README.txt')
    try:
        if not os.path.isfile(rp) or open(rp, encoding='utf-8').read() != rd: open(rp, 'w', encoding='utf-8').write(rd)
    except OSError: pass
    return jobs


if __name__ == '__main__':
    if len(sys.argv) < 3: print(__doc__); sys.exit(1)
    print(refresh(open(sys.argv[1], 'rb').read(), sys.argv[2]))
