#!/usr/bin/env python3
"""texmatfolder.py: the MATERIALS FOLDER of texture mods (user 2026-12-13: the modder must not have to know names, scales or JSON; one folder,
the file name says the surface, English names; HANDOFF 0a687).  Called by tools/texmodpack.py at every start:
    <mods>/textures/materials/<surface>.png      a seamless top-down picture of that surface (dirt.png, grass.png ...), any size, 8 bit PNG
    <mods>/textures/materials/materials.json     WRITTEN BY THE GAME: every known surface (tools/texsurfaces.json) with 'picture found', where it
                                                 is used and its settings; a player may change "contrast" (0..3) or "on" (true / false): kept
    <mods>/textures/materials/_templates/<surface>.png WRITTEN BY THE GAME: the ORIGINAL surface seen from above (1024 x 1024, seamless) to paint over
    <mods>/textures/materials/README.txt         WRITTEN BY THE GAME in the game language (~/.landstalker_lang or LANDSTALKER_LANG)
Materials are always painted at 4x (full HD detail).  Previews are rendered from the player's ROM (never shipped, never committed).
    python3 texmatfolder.py ROM MODS     refresh the folder by hand (prints what it did)"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

jobs_cache = []   # set by texmodpack (refresh result of this start)
README = {
 'en': ("MATERIALS - texture mods from one picture per surface\n\n"
        "Put a seamless picture of a surface, seen straight from above, into this folder and name it after the surface (list below),\n"
        "e.g. dirt.png. At the next start the game paints every place of that surface with it, in full HD detail, with fine new edges.\n"
        "_templates holds the ORIGINAL of every surface, seen from above: paint over it (or make your own) and save it HERE under the same name. materials.json is written by the game; you may change \"contrast\"\n"
        "(how much of the picture's own light / dark stays, 0.8 = default) or \"on\" (false = this material is not used).\n"
        "Pictures: PNG, 8 bit (RGB or RGBA), any size (1024 x 1024 works well). All texture mods: Mod Workshop > Mods > Textures on / off.\nWater: a picture makes it stand still (moving materials come later).\nSurfaces:\n"),
 'de': ("MATERIALIEN - Textur-Mods aus einem Bild pro Oberflaeche\n\n"
        "Lege ein nahtloses Bild einer Oberflaeche, genau von oben gesehen, in diesen Ordner und benenne es nach der Oberflaeche (Liste unten),\n"
        "z. B. dirt.png. Beim naechsten Start malt das Spiel jede Stelle dieser Oberflaeche damit, in voller HD-Schaerfe, mit feinen neuen Raendern.\n"
        "In _templates liegt das ORIGINAL jeder Oberflaeche, von oben gesehen: male darueber (oder mach ein eigenes) und speichere es HIER unter demselben Namen. materials.json schreibt das Spiel; du darfst \"contrast\" aendern\n"
        "(wie viel vom Hell / Dunkel des Bildes bleibt, 0.8 = Standard) oder \"on\" (false = dieses Material wird nicht benutzt).\n"
        "Bilder: PNG, 8 Bit (RGB oder RGBA), beliebige Groesse (1024 x 1024 ist gut). Alle Textur-Mods: Mod-Workshop > Mods > Textures an / aus.\nWasser: ein Bild laesst es stillstehen (bewegte Materialien kommen spaeter).\nOberflaechen:\n"),
 'fr': ("MATERIAUX - mods de textures a partir d'une image par surface\n\n"
        "Placez dans ce dossier une image sans raccord d'une surface, vue du dessus, nommee comme la surface (liste ci-dessous), p. ex. dirt.png.\n"
        "Au prochain demarrage, le jeu peint chaque endroit de cette surface avec elle, en pleine definition HD, avec de nouveaux bords fins.\n"
        "_templates contient l'ORIGINAL de chaque surface vue du dessus : peignez dessus et enregistrez-la ICI sous le meme nom. materials.json est ecrit par le jeu ; vous pouvez changer \"contrast\" (0.8 par defaut) ou \"on\".\n"
        "Images : PNG 8 bits, toute taille. Tous les mods de textures : Mod Workshop > Mods > Textures.\nEau : une image la rend immobile (materiaux animes plus tard).\nSurfaces :\n"),
 'es': ("MATERIALES - mods de texturas con una imagen por superficie\n\n"
        "Pon en esta carpeta una imagen sin costuras de una superficie, vista desde arriba, con el nombre de la superficie (lista abajo), p. ej. dirt.png.\n"
        "En el siguiente inicio el juego pinta cada lugar de esa superficie con ella, en HD completo, con bordes nuevos y finos.\n"
        "_templates contiene el ORIGINAL de cada superficie visto desde arriba: pinta encima y guardalo AQUI con el mismo nombre. materials.json lo escribe el juego; puedes cambiar \"contrast\" (0.8 por defecto) u \"on\".\n"
        "Imagenes: PNG de 8 bits, cualquier tamano. Todos los mods de texturas: Mod Workshop > Mods > Textures.\nAgua: una imagen la deja quieta (materiales animados, mas adelante).\nSuperficies:\n"),
 'it': ("MATERIALI - mod di texture da un'immagine per superficie\n\n"
        "Metti in questa cartella un'immagine senza giunture di una superficie, vista dall'alto, col nome della superficie (elenco sotto), es. dirt.png.\n"
        "Al prossimo avvio il gioco dipinge ogni punto di quella superficie con essa, in pieno HD, con bordi nuovi e fini.\n"
        "_templates contiene l'ORIGINALE di ogni superficie vista dall'alto: dipingici sopra e salvala QUI con lo stesso nome. materials.json lo scrive il gioco; puoi cambiare \"contrast\" (0.8 predefinito) o \"on\".\n"
        "Immagini: PNG a 8 bit, qualsiasi dimensione. Tutte le mod di texture: Mod Workshop > Mods > Textures.\nAcqua: un'immagine la rende ferma (materiali animati in seguito).\nSuperfici:\n"),
 'pt': ("MATERIAIS - mods de texturas com uma imagem por superfície\n\n"
        "Coloque nesta pasta uma imagem sem emendas de uma superfície, vista de cima, com o nome da superfície (lista abaixo), p. ex. dirt.png.\n"
        "Na próxima vez que iniciar, o jogo pinta com ela cada lugar dessa superfície, em HD completo, com bordas novas e finas.\n"
        "_templates contém o ORIGINAL de cada superfície visto de cima: pinte por cima e salve AQUI com o mesmo nome. materials.json é escrito pelo jogo; você pode mudar \"contrast\" (padrão 0.8) ou \"on\".\n"
        "Imagens: PNG de 8 bits, qualquer tamanho. Todos os mods de texturas: Mod Workshop > Mods > Textures.\nÁgua: uma imagem a deixa parada (materiais animados virão depois).\nSuperfícies:\n"),
 'ru': ("МАТЕРИАЛЫ - текстурные моды из одной картинки на поверхность\n\n"
        "Положите в эту папку бесшовную картинку поверхности, вид строго сверху, с именем поверхности (список ниже), напр. dirt.png.\n"
        "При следующем запуске игра раскрасит ею каждое место этой поверхности в полном HD, с новыми тонкими краями.\n"
        "В _templates лежит ОРИГИНАЛ каждой поверхности (вид сверху): рисуйте поверх и сохраните ЗДЕСЬ под тем же именем. materials.json пишет игра; можно менять \"contrast\" (0.8 по умолчанию) или \"on\".\n"
        "Картинки: PNG 8 бит, любой размер. Все текстурные моды: Mod Workshop > Mods > Textures.\nВода: картинка делает её неподвижной (анимированные материалы позже).\nПоверхности:\n"),
 'uk': ("МАТЕРІАЛИ - текстурні моди з однієї картинки на поверхню\n\n"
        "Покладіть у цю папку безшовну картинку поверхні, вид згори, з назвою поверхні (список нижче), напр. dirt.png.\n"
        "Під час наступного запуску гра розфарбує нею кожне місце цієї поверхні в повному HD, з новими тонкими краями.\n"
        "У _templates лежить ОРИГІНАЛ кожної поверхні (вид згори): малюйте поверх і збережіть ТУТ під тією ж назвою. materials.json пише гра; можна змінити \"contrast\" (0.8 типово) або \"on\".\n"
        "Картинки: PNG 8 біт, будь-який розмір. Усі текстурні моди: Mod Workshop > Mods > Textures.\nВода: картинка робить її нерухомою (анімовані матеріали пізніше).\nПоверхні:\n"),
 'ko': ("재질 - 표면마다 그림 한 장으로 만드는 텍스처 모드\n\n"
        "표면을 바로 위에서 본 이음매 없는 그림을 이 폴더에 넣고 표면 이름으로 저장하세요 (아래 목록), 예: dirt.png.\n"
        "다음 실행 때 게임이 그 표면의 모든 곳을 이 그림으로 칠합니다 (완전한 HD, 새 가장자리).\n"
        "_templates 에 각 표면의 원본 (위에서 본 모습) 이 있습니다. 그 위에 그려서 같은 이름으로 여기에 저장하세요. materials.json 은 게임이 씁니다. \"contrast\" (기본 0.8) 나 \"on\" 은 바꿔도 됩니다.\n"
        "그림: PNG 8비트, 크기 자유. 모든 텍스처 모드: Mod Workshop > Mods > Textures.\n물: 그림을 넣으면 움직이지 않습니다 (움직이는 재질은 나중에).\n표면:\n"),
 'ja': ("ざいしつ - ひょうめん ひとつに え 1まいの テクスチャ モッド\n\n"
        "ひょうめんを まうえから みた つなぎめの ない え を この フォルダに いれ、ひょうめんの なまえ (したの リスト) に して ください。れい: dirt.png\n"
        "つぎの きどうで ゲームが その ひょうめんの すべての ばしょを その え で ぬります (HD、あたらしい ふち)。\n"
        "_templates に かく ひょうめんの もとの え (まうえから) が あります。うえに かいて、おなじ なまえで ここに ほぞん して ください。materials.json は ゲームが かきます。\"contrast\" (0.8) と \"on\" は かえて よいです。\n"
        "え: PNG 8ビット、おおきさ じゆう。すべての テクスチャ モッド: Mod Workshop > Mods > Textures\nみず: え を いれると うごかなく なります (うごく ざいしつは あとで)。\nひょうめん:\n"),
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


def auto_surfaces(rom, hand):
    """one surface per room editor FILL ground with a block pattern (roomkit/grounds.json): lists of its source room, the palette colours
    of its pattern blocks (>= 3 % of their pixels), ground layer only, min_share 0.5; palette variants (same room + pattern) are one surface
    (aliases); a ground whose blocks a measured surface already covers (a shared list, most colours shared) is left to that one"""
    import romgfx, romrender, collections
    try: gr = json.load(open(os.path.join(HERE, '..', 'roomkit', 'grounds.json'), encoding='utf-8'))['grounds']
    except (OSError, ValueError, KeyError): return {}
    out = {}; seen = {}
    for g in gr:
        pat, room = g.get('pattern'), g.get('room')
        if not pat or room is None or g.get('kind', 0): continue
        sig = (room, json.dumps(pat))
        if sig in seen: out[seen[sig]][0].setdefault('aliases', []).append(g['key']); continue
        gg = romgfx.room_gfx(rom, room); e = gg['entry']; tc = romrender.tile_cache(gg['tiles']); B = gg['blocks']
        lists = ['g%02Xp' % e[4], 'g%02Xs%d' % (e[4], e[7] >> 5)]
        cnt = collections.Counter()
        for row in pat:
            for bg, fg in row:
                for b in (bg, fg):
                    if not b & 0x3FF: continue
                    for k in range(4):
                        w = B[b & 0x3FF][k]
                        if (w >> 13) & 3: continue
                        for r_ in tc(w & 0x7FF, (w >> 11) & 1, (w >> 12) & 1):
                            for ci in r_:
                                if ci: cnt[ci] += 1
        tot = sum(cnt.values()) or 1; cols = sorted(c for c, n in cnt.items() if n >= 0.03 * tot)
        if not cols: continue
        if any(set(he['lists']) & set(lists) and len(set(he['colours']) & set(cols)) * 2 >= len(cols) for es in hand.values() for he in es): continue
        ph, pw = len(pat), max(len(r) for r in pat)
        out[g['key']] = [{"lists": lists, "colours": cols, "specks": [], "min_share": 0.5, "ground_only": True, "palette_room": room, "auto": True,
                          "label": g.get('label', ''), "group": g.get('group', ''), "room": room, "pattern": pat, "crop": 256 * max(ph, pw)}]
        seen[sig] = g['key']
    return merge_same(rom, hand, out)


def drawing_sigs(rom, e):
    """the surface's drawing as colour indices (palette independent), at every animation frame of its room (water: the same water at another moment)"""
    import romgfx, romrender
    room = e.get('template_room', e.get('room')); pat = e.get('pattern') or ([[[e['template_block'], 0]]] if e.get('template_block') is not None else None)
    if room is None or not pat: return set()
    g = romgfx.room_gfx(rom, room); B = g['blocks']; sigs = set(); nf = max([a['frames'] for a in g['anim']] + [1])
    for f in range(min(nf, 16)):
        tc = romrender.tile_cache(romgfx.apply_anim(g['tiles'], rom, g['anim'], f) if g['anim'] else g['tiles']); out = []
        for row in pat:
            for bg, fg in row:
                b = (bg or fg) & 0x3FF
                for k in range(4):
                    w = B[b][k]; out += [ci for r in tc(w & 0x7FF, (w >> 11) & 1, (w >> 12) & 1) for ci in r]
        if len(out) == 256:   # one block: the same drawing shifted (a water pattern starting elsewhere) counts as the same: the smallest of all cyclic shifts
            out = min(tuple(out[((fy * 15 + (1 - 2 * fy) * y + dy) % 16) * 16 + (fx * 15 + (1 - 2 * fx) * x + dx) % 16] for y in range(16) for x in range(16)) for dy in range(16) for dx in range(16) for fx in (0, 1) for fy in (0, 1))   # + mirrored / turned (water_2 = water_1 turned by 180 degrees)
        sigs.add(tuple(out))
    return sigs


def merge_same(rom, hand, auto):
    """surfaces with the SAME DRAWING (same colour-index pattern, palette ignored; animated water: at any of its frames) become ONE surface:
    one picture covers all of them, the game tints it per room (user 2026-12-13: 'Gras und Gras Tibor ist doch ein und dasselbe')"""
    sig = {}
    for k, es in list(hand.items()) + list(auto.items()): sig[k] = drawing_sigs(rom, es[0])
    out = {}
    for k in list(auto):
        tgt = next((h for h in list(hand) + list(out) if h != k and sig.get(h) and sig[h] & sig[k]), None)
        if tgt is None: out[k] = auto[k]; continue
        dest = hand[tgt] if tgt in hand else out[tgt]
        for e in auto[k]: dest.append(dict(e, merged_from=k))
        dest[0].setdefault('aliases', []).extend([k] + auto[k][0].get('aliases', []))
        sig[tgt] |= sig[k]
    return out


def template(rom, e, path):
    """the ORIGINAL surface seen from above, 1024 x 1024: ground point (gx, gy) -> screen (gx - gy, (gx + gy) / 2) -> the pattern block on the
    BG lattice (block (x, y) at (16 (x - y), 8 (x + y)), 16 x 16) -> its pixel; 256 px = one ground cell (16 units); seamless (the pattern repeats)"""
    import romgfx, romrender, texmod
    room = e.get('template_room', e.get('room')); pat = e.get('pattern')
    if room is None: return False
    g = romgfx.room_gfx(rom, room); tc = romrender.tile_cache(g['tiles']); B = g['blocks']; prgb = [romrender.md_to_rgb(c) for c in [0, 0x0CCC] + g['pal0'] + [0]]
    if not pat: pat = [[[e['template_block'], 0]]]
    ph = len(pat); cache = {}
    def pix(b, u, v):
        if (b, u, v) not in cache:
            w = B[b][(v // 8) * 2 + u // 8]; ci = tc(w & 0x7FF, (w >> 11) & 1, (w >> 12) & 1)[v % 8][u % 8]
            cache[(b, u, v)] = prgb[ci] if ci and not (w >> 13) & 3 else None
        return cache[(b, u, v)]
    S = 1024; px = bytearray(S * S * 4)
    for Y in range(S):
        for X in range(S):
            gx, gy = X / 16.0, Y / 16.0; sx, sy = gx - gy, (gx + gy) / 2.0
            d = int(math.floor(sx / 16.0)); s0 = int(math.floor(sy / 8.0)); s_ = s0 if (s0 - d) % 2 == 0 else s0 - 1
            x, y = (s_ + d) // 2, (s_ - d) // 2; u, v = int(sx - 16 * d), int(sy - 8 * s_)
            row = pat[y % ph]; bg, fg = row[x % len(row)]
            c = (pix(bg & 0x3FF, u, v) if bg & 0x3FF else None) or (pix(fg & 0x3FF, u, v) if fg & 0x3FF else None) or (0, 0, 0)
            o = (Y * S + X) * 4; px[o:o + 4] = bytes((c[0], c[1], c[2], 255))
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True); texmod.png_rgba(path, S, S, px); return True


surf_cache = None   # the surfaces of this start (hand + auto), set by refresh for texmodpack


def refresh(rom, mods, log=print):
    """write materials.json / README.txt / _templates of <mods>/textures/materials; -> [(surface, picture path, contrast)] of the materials to paint"""
    import texmaterial, texmod
    d = os.path.join(mods, 'textures', 'materials'); os.makedirs(d, exist_ok=True)
    global surf_cache
    sf = dict(texmaterial.surfaces())
    if rom: sf.update(auto_surfaces(rom, sf))
    surf_cache = sf; jp = os.path.join(d, 'materials.json'); old = {}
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
        tpl = os.path.join(d, '_templates', s + '.png')
        if rom and not os.path.isfile(tpl) and os.environ.get('LANDSTALKER_TEMPLATES_LATER') != '1':   # LANDSTALKER_TEMPLATES_LATER=1: firstrun.py paints the templates of the surfaces beside the running game (half a minute on the first start)
            e0 = next((e for e in sf[s] if e.get('pattern') or e.get('template_room') is not None), None)
            new = tpl[:-4] + '.new.png'   # whole or not at all: the player may close everything meanwhile
            if e0 and template(rom, e0, new) and os.path.isfile(new): os.replace(new, tpl); log('texmodpack: template %s written' % os.path.relpath(tpl, mods))
        out[s] = {"picture": s + '.png', "picture found": found, "on": on, "contrast": con, "used in": where(rom, lists, L, names) if rom else [], "template": "_templates/" + s + ".png", "label": sf[s][0].get('label', ''), "also": sf[s][0].get('aliases', []), "checked by eye": not sf[s][0].get('auto', False)}
        if found and on: jobs.append((s, pic, con))
    try:   # templates of surfaces that are gone (merged into another: same drawing) are removed; only the game writes into _templates
        td = os.path.join(d, '_templates')
        for f in os.listdir(td):
            if f.endswith('.png') and not f.endswith('.new.png') and f[:-4] not in sf: os.remove(os.path.join(td, f)); log('texmodpack: template %s removed (merged)' % f)
    except OSError: pass
    txt = json.dumps({"_about": "Written by the game at every start (tools/texmatfolder.py). Put <surface>.png next to this file; you may change \"contrast\" and \"on\".", "materials": out}, ensure_ascii=False, indent=1) + "\n"
    try:
        if not os.path.isfile(jp) or open(jp, encoding='utf-8').read() != txt: open(jp, 'w', encoding='utf-8').write(txt)
    except OSError: pass
    lang = game_lang(); rd = README[lang] + ''.join('  %-22s %-16s %s\n' % (s + '.png', out[s]['label'], ', '.join(out[s]['used in'][:4])) for s in sorted(out))
    rp = os.path.join(d, 'README.txt')
    try:
        if not os.path.isfile(rp) or open(rp, encoding='utf-8').read() != rd: open(rp, 'w', encoding='utf-8').write(rd)
    except OSError: pass
    return jobs


if __name__ == '__main__':
    if len(sys.argv) < 3: print(__doc__); sys.exit(1)
    print(refresh(open(sys.argv[1], 'rb').read(), sys.argv[2]))
