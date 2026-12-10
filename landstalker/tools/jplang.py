#!/usr/bin/env python3
"""jplang.py ROM OUTDIR -- the language 'Japanese' = the ORIGINAL Japanese text of 'Landstalker - Koutei no Zaihou', built on the player's machine from his own Japanese ROM
(user 2026-11-14: 'mach japanisch durch; die Sprache soll nur zur Auswahl stehen, wenn eine japanische ROM gefunden wurde').
 * The Japanese ROM is looked for in the folder of ROM (header region 'J', name LAND STALKER, 2 MB).  None -> OUTDIR/ja.bin is removed and 'ja' leaves OUTDIR/index.txt.
 * Text: the Japanese strings are decoded from that ROM (same Huffman scheme as tools/stringdump.py, Japanese tables: offsets $23C94, trees $23E8E, 8 bank pointers at $38532,
   string begin code $E9, controls $EA + k with the meanings of stringdump.CONTROL).  The game asks for the ENGLISH string ids, so lang/ja_map.json (shipped, numbers only)
   says which Japanese string(s) belong to each English id ("jp": [index, ...] in decode order, "part": [k, n] = piece k of n when the English release split one Japanese
   string).  Head ({Speaker}) and end codes come from the English string (the scripts expect them), the body (lines, pages, pauses, {Item} / {Number}) from the Japanese one;
   a string whose {Item} / {Number} count differs stays English.
 * Font: the glyphs of the Japanese main font ($2B4B8, 30 bytes each); kana with voicing marks (the Japanese ROM stores the mark BEFORE the kana and prints it as an
   own character) are composed into one glyph.  Codes: names (bytes) and the most frequent characters get $6C..$FF, the rest $101.. ; the low byte never hits a code the
   printer treats specially ($00 space, $7B / $7C marks), except on purpose: the speech bracket gets low byte $47 (CHR_BEGIN_TALK: speech blips start like in the
   Japanese game) and the ellipsis dot low byte $40 (CHR_ELLIPSIS_DOT: no blip).
 * Names: the character / special name tables of the Japanese ROM ($2A2EA / $2A3E4); item names stay English (the menus draw them with the 8x8 menu font, which has no kana).
 * Output: OUTDIR/ja.bin (LKLG version 3: glyph entries with a 16-bit code), line 'ja<TAB>Japanese' in OUTDIR/index.txt.  Local only (ROM-derived), like build/lang/*.bin."""
import json, os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stringdump as sd
import langbuild as lb

JP_HUFF_OFFS, JP_HUFF_TREES, JP_BANKS, JP_NBANKS, JP_BEGIN = 0x23C94, 0x23E8E, 0x38532, 8, 0xE9
JP_FONT, JP_NAMES = 0x2B4B8, (("char", 0x2A2EA, 61), ("special", 0x2A3E4, 15))
J_DAK, J_HANDAK, J_SPACE, J_DOT, J_TALK, J_YESNO = 123, 124, 0, 0xD8, 0xD9, 236
SKIP_EN = set(range(0x0002, 0x0004)) | set(range(0x001D, 0x004E))   # Use / Equip and the debug menus stay English; Yes / No (0000 / 0001, the YesNoPrompt $024724 prints them with the dialogue printer) = Japanese (user 2026-11-17)
HERE = os.path.dirname(os.path.abspath(__file__))
# order of the Japanese main font (code = index), only used for the few own lines of lang/ja_map.json ("text": English-only lines of the English release)
JP_CHARSET = ' 0123456789あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんぁぃぅぇぉゃゅょっアイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンァィゥェォャュョッ、。゛゜ー!?※東西南北上中下道具屋教会宿神父冒険記録毒呪治療金貨枚買階本売泊客品男女子供人族殿公爵領主兵悪霊年月日財宝地図実灯台家店町村滝岬島海沼湖港城塔森橋団気船箱魔命危美長古老作名商大・「」↘↖↙↗王剣士国本法ABC.'



JP_SHA1 = 'cdbc7cd9ceb181cad9e49b641ff717072546f0d9'   # LK_JPROMSUM v1 (user 2026-11-19): the one supported dump (README 'Download and start'); the runtime checks its CRC32 60D4CEDB


def is_jp(rom, name=None):
    if not (len(rom) == 0x200000 and rom[0x1F0:0x1F4].strip() == b'J' and b'LANDSTALKER' in rom[0x120:0x150].upper().replace(b' ', b'')): return False
    import hashlib
    if hashlib.sha1(rom).hexdigest() != JP_SHA1:
        print('jplang: %s has a Japanese header but is not the supported dump (SHA-1 %s, want %s): ignored' % (name or 'a ROM', hashlib.sha1(rom).hexdigest(), JP_SHA1)); return False
    return True


def find_jp(rompath):
    d = os.path.dirname(os.path.abspath(rompath)) if os.path.isfile(rompath) else rompath
    for f in sorted(os.listdir(d)):
        p = os.path.join(d, f)
        if os.path.isfile(p) and os.path.getsize(p) == 0x200000:
            r = open(p, 'rb').read()
            if is_jp(r, f): return f, r
    return None, None


def jp_strings(rom):
    """-> list of code lists in decode order (bank by bank), like the Japanese string ids"""
    save = sd.HUFF_OFFS, sd.HUFF_TREES, sd.STR_BEGIN
    sd.HUFF_OFFS, sd.HUFF_TREES, sd.STR_BEGIN = JP_HUFF_OFFS, JP_HUFF_TREES, JP_BEGIN
    try:
        banks = [struct.unpack('>I', rom[JP_BANKS + 4 * i:JP_BANKS + 4 * i + 4])[0] for i in range(JP_NBANKS)]
        out = []
        for b, start in enumerate(banks):
            pos, idx = start, 0
            while idx < 256 and (b + 1 >= len(banks) or pos < banks[b + 1]) and rom[pos] != 0:
                codes, pos = sd.decode_codes(rom, pos); out.append(codes); idx += 1
        return out
    finally:
        sd.HUFF_OFFS, sd.HUFF_TREES, sd.STR_BEGIN = save


def jp_names(rom):
    res = {}
    for name, start, count in JP_NAMES:
        p = start
        for i in range(count):
            n = rom[p]; res['%s:%02d' % (name, i)] = list(rom[p + 1:p + 1 + n]); p += 1 + n
    # LK_JPITEMS v3: the item names follow (default name: 1 entry, then 64 items, $2A43A) like in the US ROM; in Japanese they are the DIALOGUE item names ({Item})
    p += 1 + rom[p]
    for i in range(64):
        n = rom[p]; res['item:%02d' % i] = list(rom[p + 1:p + 1 + n]); p += 1 + n
    # LK_JPMENUNAMES v1 (user 2026-11-22: 'wie ist es im japanischen Original?'): the menu strings (file select: New Game / Start / Copy / Delete / Yes / No / the save
    # place 'マサンの教会' ...) from the Japanese MenuStringTable $2A648 (LoadUncompressedString $2A232: lea $2A648(pc) for index >= $40; US $29A0A); 00 / 01 (the
    # one-letter ATK / DEF labels of the US menu) stay English.  Printed by PrintStringDirect with 16-bit codes (patch_lang.py LK_LGWNAME v1)
    if rom[0x2A244:0x2A248] == bytes.fromhex('45fa0402'):
        p = 0x2A648
        for i in range(29):
            n = rom[p]
            if i >= 2: res['menu:%02d' % i] = list(rom[p + 1:p + 1 + n])
            p += 1 + n
    return res


# a token list: ('g', jp code or (mark, code)) / ('c', k)
def tok(codes):
    out, mark = [], None
    for c in codes:
        if c >= 0xEA: out.append(('c', c - 0xEA)); continue
        if c in (J_DAK, J_HANDAK): mark = c; continue
        out.append(('g', (mark, c) if mark else c)); mark = None
    return out


K = {v: k for k, v in sd.CONTROL.items()}
END = {K['WaitInput'], K['ContinuePrompt'], K['NewLine'], K['NewLinePrompt']}
PAUSE = {K['Pause1s'], K['Pause1sOrInput'], K['Pause1_5sOrInput'], K['Pause2sOrInput']}


def body_of(codes):
    t = tok(codes)
    while t and t[0] in (('c', K['Speaker']),): t = t[1:]
    while t and (t[-1][0] == 'c' and t[-1][1] in END or t[-1] in (('g', J_YESNO), ('g', J_SPACE))): t = t[:-1]
    return t


def split_parts(t, n, weights):
    """cut a token list into n pieces at page / line / space boundaries near the proportional targets"""
    if n == 1: return [t]
    total = sum(weights); cuts = []; acc = 0
    cand = [i for i, x in enumerate(t) if x == ('c', K['ContinuePrompt'])] or []
    lines = [i for i, x in enumerate(t) if x == ('c', K['SoftNewLine'])]
    spaces = [i for i, x in enumerate(t) if x == ('g', J_SPACE)]
    for k in range(n - 1):
        acc += weights[k]; target = len(t) * acc / total
        best = None
        for pool, pen in ((cand, 0), (lines, 6), (spaces, 12)):
            for i in pool:
                if cuts and i <= cuts[-1]: continue
                d = abs(i - target) + pen
                if best is None or d < best[0]: best = (d, i)
        cuts.append(best[1] if best else int(target))
    out, s = [], 0
    for c in cuts + [len(t)]:
        piece = t[s:c]
        while piece and piece[0] in (('c', K['ContinuePrompt']), ('c', K['SoftNewLine']), ('g', J_SPACE)): piece = piece[1:]
        out.append(piece); s = c
    return out


def text_tokens(s):
    """own line (kana, '|' = line break, '#' = page break, {Pause1s} ...) -> tokens; voiced kana are split into mark + base like the ROM stores them"""
    import unicodedata
    out = []
    for part in re.findall(r'\{\w+\}|.', s):
        if part.startswith('{'): out.append(('c', K[part[1:-1]])); continue
        if part == '|': out.append(('c', K['SoftNewLine'])); continue
        if part == '#': out.append(('c', K['ContinuePrompt'])); continue
        d = unicodedata.normalize('NFD', part)
        if len(d) == 2 and d[1] in '\u3099\u309a': out.append(('g', (J_DAK if d[1] == '\u3099' else J_HANDAK, JP_CHARSET.index(d[0])))); continue
        out.append(('g', JP_CHARSET.index(part)))
    return out


def tokens_text(t):
    """tokens -> the readable form of text_tokens ('|' line, '#' page, {Code}, voiced kana composed) for the Mod Workshop"""
    import unicodedata
    out = []
    for kind, v in t:
        if kind == 'c': out.append('|' if v == K['SoftNewLine'] else '#' if v == K['ContinuePrompt'] else '{%s}' % sd.CONTROL.get(v, 'Ctl%d' % v)); continue
        if isinstance(v, tuple):
            m, c = v; ch = JP_CHARSET[c] if c < len(JP_CHARSET) else '?'
            out.append(unicodedata.normalize('NFC', ch + ('\u3099' if m == J_DAK else '\u309a'))); continue
        out.append(JP_CHARSET[v] if v < len(JP_CHARSET) else '?')
    return ''.join(out)


def tokens_codes(t):
    """tokens -> the Japanese ROM's byte form (a voiced kana = mark byte, then the base letter), as jp_names gives it"""
    out = []
    for kind, v in t:
        if kind == 'c': out.append(0xEA + v)
        elif isinstance(v, tuple): out += [v[0], v[1]]
        else: out.append(v)
    return out


def bad_letters(s):
    """the letters of an own text the Japanese game font has not (and unknown {codes}); empty = fine"""
    import unicodedata
    bad = []
    for part in re.findall(r'\{\w+\}|.', s):
        if part.startswith('{'):
            if part[1:-1] not in K: bad.append(part)
            continue
        if part in '|#' or part in JP_CHARSET: continue
        d = unicodedata.normalize('NFD', part)
        if len(d) == 2 and d[1] in '\u3099\u309a' and d[0] in JP_CHARSET: continue
        bad.append(part)
    return sorted(set(bad))


def base_pieces(en, jmap, js):
    """the Japanese text pieces per English id (token lists): the Japanese strings split like the English release, own lines of ja_map.json"""
    pieces, groups = {}, {}
    for k, v in jmap.items():
        if not k.startswith('0') and not re.fullmatch('[0-9A-F]{4}', k): continue
        if int(k, 16) in SKIP_EN or k not in en: continue
        if v.get('text'): pieces[k] = text_tokens(v['text']); continue
        if not v.get('jp'): continue
        groups.setdefault(tuple(v['jp']), []).append((v['part'][0], v['part'][1], k))
    for jl, members in groups.items():
        t = []
        for n_, j in enumerate(jl):
            if j >= len(js): t = None; break
            b = body_of(js[j])
            if n_: t += [('c', K['ContinuePrompt'])]
            t += b
        if t is None: continue
        members.sort(); n = max(m[1] for m in members)
        if len(members) != n: n = len(members)
        w = [max(8, len(re.sub(r'\{[^}]*\}', '', en[m[2]]))) for m in members]
        for (p, _, k), piece in zip(members, split_parts(t, n, w)): pieces[k] = piece
    return pieces


def current_blocks(rompath):
    """{block: {key: readable Japanese text}} for the Mod Workshop: strings (from the Japanese ROM), ui_text / map_areas (lang/ja_map.json), friday (hint id: text)"""
    t = current_texts(rompath)
    if not t: return {}
    import fridaylang
    jmap = json.load(open(os.path.join(HERE, '..', 'lang', 'ja_map.json'), encoding='utf-8'))
    hs = fridaylang.hints()
    name, jrom = find_jp(rompath)
    nms = {k: tokens_text(tok(v)) for k, v in jp_names(jrom).items() if len(v) <= 40} if jrom else {}   # (char:60 is a long leftover, not a name)
    en = sd.decode_all(open(rompath, 'rb').read())
    end = {k: tokens_text(p) for k, p in base_pieces(en, jmap.get('ending_jp', {}), jp_strings(jrom)).items()} if jrom else {}   # LK_ENDING v1: the Original ending (the Japanese ROM's own text)
    return {'strings': t, 'ending_jp': end, 'names': nms, 'ui_text': dict(jmap.get('ui_text', {})), 'map_areas': dict(jmap.get('map_areas', {})),
            'friday': {hs[sid - fridaylang.FRIDAY_BASE].get('id', ''): txt for sid, txt in fridaylang.entries('ja')}}


def current_texts(rompath):
    """{English id: readable Japanese text} for the Mod Workshop (tools/modwsdata.py); {} without a Japanese ROM"""
    name, jrom = find_jp(rompath)
    if not jrom: return {}
    en = sd.decode_all(open(rompath, 'rb').read())
    jmap = json.load(open(os.path.join(HERE, '..', 'lang', 'ja_map.json'), encoding='utf-8'))
    return {k: tokens_text(t) for k, t in base_pieces(en, jmap, jp_strings(jrom)).items()}


def apply_mod(pieces, en, jmap=None, fri=None, names=None, end_pieces=None):
    """MOD LAYER (Mod Workshop 2026-12-02): own Japanese texts of <mods>/lang/ja.json: 'strings' replace the pieces (the form of tokens_text);
    'ui_text' (menu words: kana / ASCII only, the 8x8 kana font) and 'map_areas' (the text font's letters) go into jmap; 'friday' {hint id: text, '|' = line}
    into fri {index: text}; 'names' {char:NN / special:NN / item:NN / menu:NN: name} into names (ROM byte form, the text font's letters, at most 12).  -> (number used, [(block, key, why)] refused)"""
    import modlayer, uiwide, fridaylang
    mod = modlayer.build_lang_mod('ja')   # (own texts switched off in the Mod Workshop: {})
    def blk(b): return mod.get(b) if isinstance(mod.get(b), dict) else {}
    n, bad = 0, []
    for k, t in blk('strings').items():
        if not isinstance(t, str) or not t: continue
        if not re.fullmatch('[0-9A-F]{4}', k) or k not in en or int(k, 16) in SKIP_EN: bad.append(('strings', k, 'no such dialogue text')); continue
        b = bad_letters(t)
        if b: bad.append(('strings', k, 'the Japanese game font has not: ' + ' '.join(b)[:60])); continue
        if en[k].count('{Item}') != t.count('{Item}') or en[k].count('{Number}') != t.count('{Number}'): bad.append(('strings', k, '{Item} / {Number} must be as often as in the English text')); continue
        pieces[k] = text_tokens(t); n += 1
    if end_pieces is not None:   # LK_ENDING v1: block ending_jp = the lines of Ending = Original (same rules as the dialogue)
        for k, t in blk('ending_jp').items():
            if not isinstance(t, str) or not t: continue
            if k not in end_pieces: bad.append(('ending_jp', k, 'no such line of the Original ending')); continue
            b = bad_letters(t)
            if b: bad.append(('ending_jp', k, 'the Japanese game font has not: ' + ' '.join(b)[:60])); continue
            end_pieces[k] = text_tokens(t); n += 1
    if jmap is not None:
        uit = jmap.setdefault('ui_text', {})
        for k, t in blk('ui_text').items():
            if not isinstance(t, str) or not t: continue
            if k not in uit: bad.append(('ui_text', k, 'no such menu word in Japanese')); continue
            b = sorted({c for c in t if ord(c) >= 0x80 and (uiwide.glyph8(c) is None or bad_letters(c))})   # (voiced kana are a base letter + mark in the text font)
            if b: bad.append(('ui_text', k, 'menu words take kana and ASCII only, not: ' + ' '.join(b)[:50])); continue
            uit[k] = t; n += 1
        ma = jmap.setdefault('map_areas', {}); keys = {k_ for k_, _ in lb.MAP_AREAS}
        for k, t in blk('map_areas').items():
            if not isinstance(t, str) or not t: continue
            if k not in keys: bad.append(('map_areas', k, 'no such map area')); continue
            b = bad_letters(t)
            if b or '{' in t or '|' in t or '#' in t: bad.append(('map_areas', k, 'the Japanese game font has not: ' + ' '.join(b or ['{ | #'])[:60])); continue
            ma[k] = t; n += 1
    if fri is not None:
        ids = {h.get('id'): i for i, h in enumerate(fridaylang.hints())}
        for k, t in blk('friday').items():
            if not isinstance(t, str) or not t: continue
            if k not in ids: bad.append(('friday', k, 'no such Friday hint')); continue
            b = bad_letters(t.replace('|', ''))
            if b or '{' in t or '#' in t: bad.append(('friday', k, 'the Japanese game font has not: ' + ' '.join(b or ['{ #'])[:60])); continue
            fri[ids[k]] = t; n += 1
    if names is not None:
        for k, t in blk('names').items():
            if not isinstance(t, str) or not t: continue
            if k not in names: bad.append(('names', k, 'no such name in the Japanese game')); continue
            b = bad_letters(t)
            if b or any(c in t for c in '{}|#'): bad.append(('names', k, 'the Japanese game font has not: ' + ' '.join(b or ['{ } | #'])[:60])); continue
            if len(text_tokens(t)) > 12: bad.append(('names', k, 'longer than 12 letters')); continue
            names[k] = tokens_codes(text_tokens(t)); n += 1
    for b_ in mod:
        if b_ not in ('meta', 'strings', 'ending_jp', 'ui_text', 'map_areas', 'friday', 'names') and mod[b_]: bad.append((b_, '', 'Japanese: this block cannot be changed'))
    return n, bad


def glyph(rom, c):
    b = rom[JP_FONT + 30 * c:JP_FONT + 30 * c + 30]
    return [b[2 * i] << 8 | b[2 * i + 1] for i in range(15)]


def compose(rom, g):
    if not isinstance(g, tuple): return glyph(rom, g)
    mark, c = g; r = glyph(rom, c); m = glyph(rom, mark)
    for i in range(4): r[i] |= (m[i] << 1) & 0xFFFF   # the Japanese printer draws the mark (4 rows) and steps back to 1 px after its start
    return r


def width(rows):
    last = -1
    for r in rows:
        for k in range(16):
            if r & (0x8000 >> k): last = max(last, k)
    return 8 if last < 0 else last + 3


def main():
    rompath, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    idxf = os.path.join(out, 'index.txt'); target = os.path.join(out, 'ja.bin')
    idx = [l for l in (open(idxf, encoding='utf-8').read().splitlines() if os.path.exists(idxf) else []) if l and not l.startswith('ja\t')]
    name, jrom = find_jp(rompath)
    if not jrom:
        if os.path.exists(target): os.remove(target)
        open(idxf, 'w', encoding='utf-8').write('\n'.join(idx) + ('\n' if idx else ''))
        print('jplang: no Japanese ROM next to %s: no Japanese language' % rompath); return
    us = open(rompath, 'rb').read(); en = sd.decode_all(us)
    jmap = json.load(open(os.path.join(HERE, '..', 'lang', 'ja_map.json'), encoding='utf-8'))
    js = jp_strings(jrom)
    # pieces per English id
    pieces = base_pieces(en, jmap, js)
    end_pieces = base_pieces(en, jmap.get('ending_jp', {}), js)   # LK_ENDING v1: Ending = Original = the Japanese ROM's own ending (string id | $4000); the normal lines = Alternate ('We're rich', own kana lines)
    fri = {}; names = jp_names(jrom)
    nmod, modbad = apply_mod(pieces, en, jmap, fri, names, end_pieces)   # MOD LAYER: own Japanese texts (<mods>/lang/ja.json): dialogue, menu words, map areas, Friday hints, names
    # release 2.0: Friday hints in Japanese (lang/friday_hints.json "ja", tools/fridaylang.py): her name + 「text」, own line wrap below
    import fridaylang
    fhj = [(sid, [text_tokens(seg) for seg in (fridaylang.NAME['ja'].rstrip(':') + '「' + fri.get(sid - fridaylang.FRIDAY_BASE, t) + '」').split('|')]) for sid, t in fridaylang.entries('ja')]
    # glyph codes: names first (bytes), then by frequency   (names: read above, own names already in)
    freq = {}
    def _tt(ch):
        try: return text_tokens(ch)
        except (ValueError, KeyError): return []
    uit = jmap.get('ui_text', {})   # LK_UIWIDE v1 (release 2.0): the options menu in kana (tools/uiwide.py)
    uich = [x for v in uit.values() for ch in v if ord(ch) >= 0x80 for x in _tt(ch)]
    for p in list(pieces.values()) + list(end_pieces.values()) + [x for _, segs in fhj for x in segs] + [uich]:
        for x in p:
            if x[0] == 'g' and x[1] != J_SPACE: freq[x[1]] = freq.get(x[1], 0) + 1
    name_gl = []
    for v in names.values():
        for x in tok(v):
            if x[0] == 'g' and x[1] != J_SPACE and x[1] not in name_gl: name_gl.append(x[1])
    area_toks = {i: text_tokens(jmap.get('map_areas', {})[k]) for i, (k, _) in enumerate(lb.MAP_AREAS) if k in jmap.get('map_areas', {})}   # LK_RMNAMES v1: dungeon names on the room map
    ag = []
    for tl in area_toks.values():
        for x in tl:
            if x[0] == 'g' and x[1] != J_SPACE and x[1] not in ag: ag.append(x[1])
    name_gl = ag + [g for g in name_gl if g not in ag]   # the dungeon names first: their glyphs must be byte codes too
    order = name_gl + sorted((g for g in freq if g not in name_gl), key=lambda g: -freq[g])
    code, fixed = {J_SPACE: 0}, {J_TALK: 0x147, J_DOT: 0x140}
    code.update(fixed)
    free_lo = [c for c in range(0x6C, 0x100) if c not in (0x7B, 0x7C)]
    free_hi = [c for c in range(0x101, 0x800) if (c & 0xFF) not in (0x00, 0x40, 0x47, 0x7B, 0x7C)]
    for g in order:
        if g in code: continue
        code[g] = (free_lo or free_hi).pop(0)
    rows = {c: compose(jrom, g) for g, c in code.items() if c}
    W = {c: width(r) for c, r in rows.items()}; W[0] = 8
    # strings -> words (EN head / tail, Japanese body), line check
    HL = {k: lb.HANDLER[k] for k in range(len(lb.HANDLER))}
    strs, blob, kept, eng = [], bytearray(), 0, 0
    for k, p, sid in [(k, pieces[k], int(k, 16)) for k in sorted(pieces)] + [(k, end_pieces[k], int(k, 16) | 0x4000) for k in sorted(end_pieces)]:   # LK_ENDING v1
        e = en[k]
        if e.count('{Item}') != sum(1 for x in p if x == ('c', K['Item'])) or e.count('{Number}') != sum(1 for x in p if x == ('c', K['Number'])):
            eng += 1; os.environ.get('JPLANG_V') and print('  stays English:', k); continue
        head = [('c', K['Speaker'])] if e.startswith('{Speaker}') else []
        if head and p and p[0] == ('g', J_TALK): p = p[1:]
        while p and p[-1][0] == 'c' and p[-1][1] in PAUSE: p = p[:-1]   # the English end decides the timing (auto-advancing cutscene lines end with pauses)
        m = re.search(r'((?:\{(?:ContinuePrompt|WaitInput|NewLine|NewLinePrompt|Pause1s|Pause1sOrInput|Pause1_5sOrInput|Pause2sOrInput)\})+)$', e)
        tail = [('c', K[x]) for x in re.findall(r'\{(\w+)\}', m.group(1))] if m else []
        words = []
        for x in head + p + tail:
            if x[0] == 'c': words.append(~HL[x[1]] & 0xFFFF)
            else: words.append(code[x[1]])
        strs.append((sid, len(blob), len(words))); blob += b''.join(struct.pack('>H', w) for w in words) + b'\xff\xff'; kept += 1
    nfh = 0
    for sid, segs in fhj:   # release 2.0: wrap at the real glyph widths (236 px like tools/langwrap.py), a ContinuePrompt after every 3 lines and at the end
        lines = []
        for seg in segs:
            cur, w = [], 0
            for x in seg:
                if x[0] != 'g': continue
                gw = W.get(code[x[1]], 8)
                if cur and w + gw > 236 and x[1] not in (JP_CHARSET.index('、'), JP_CHARSET.index('。'), JP_CHARSET.index('!'), JP_CHARSET.index('?'), JP_CHARSET.index('」')):
                    sp = max((i for i, c in enumerate(cur) if c == 0), default=-1)   # break at the last space between phrases when there is one
                    if sp > 0: lines.append(cur[:sp]); cur = cur[sp + 1:]
                    else: lines.append(cur); cur = []
                    w = sum(W.get(c, 8) for c in cur)
                if not cur and code[x[1]] == 0: continue   # no space at a line start
                cur.append(code[x[1]]); w += gw
            lines.append(cur)
        words = []
        for i, ln in enumerate(lines):
            if i:
                if i % 3 == 0: words.append(~HL[K['ContinuePrompt']] & 0xFFFF)
                words.append(~HL[K['SoftNewLine']] & 0xFFFF)
            words += ln
        words.append(~HL[K['ContinuePrompt']] & 0xFFFF)
        strs.append((sid, len(blob), len(words))); blob += b''.join(struct.pack('>H', w) for w in words) + b'\xff\xff'; nfh += 1
    print('jplang: %d Friday hints' % nfh)
    nm = []
    for key, v in names.items():
        tab, i = key.split(':'); cs = [code.get(x[1], 0) if x[0] == 'g' else 0 for x in tok(v)]
        data = b''.join(struct.pack('>H', c) for c in cs)   # LK_RMNAMES v1: file version 4 = 16-bit name codes (no byte limit; patch_lang.py CopyStringToBuffer wrapper)
        if len(data) > 255: continue   # char:60 of the Japanese table is a long leftover, not a name
        # item names: index | $40 = only for {Item} in the dialogue (patch_lang.py lk_lg_inpc); the menus keep the English names (8x8 menu font)
        nm.append((lb.TABLES[tab], int(i) | (0x40 if tab == 'item' else 0), len(blob), len(data))); blob += data
    # LK_JPITEMS v2 (user 2026-11-13: 'im Englischen passt es, auf Japanisch ist es wieder das Spell Book'): item names stay English in Japanese (8x8 menu font, no kana),
    # so Options > Items = Japanese needs the English names of the four items here too (index | $80, ROM glyph codes < $6C = the same in ja.bin)
    eij = json.load(open(os.path.join(HERE, '..', 'lang', 'en_items.json'), encoding='utf-8')).get('items_jp', {}).get('names', {})
    for key, ent in eij.items():
        tab, i = key.split(':'); data = bytes(v for t, v in lb.tokens(ent['t']))
        assert all(c < 0x6C for c in data), key
        data = b''.join(struct.pack('>H', c) for c in data)   # version 4: 16-bit names
        nm.append((lb.TABLES[tab], int(i) | 0x80, len(blob), len(data))); blob += data
    for i, tl in area_toks.items():   # LK_RMNAMES v1: table 5 = dungeon names (bytes)
        cs = [code.get(x[1], 0) if x[0] == 'g' else 0 for x in tl]
        data = b''.join(struct.pack('>H', c) for c in cs); nm.append((lb.TABLES['area'], i, len(blob), len(data))); blob += data
    gl = sorted((c, r) for c, r in rows.items() if c)
    import uiwide
    def _code(ch):
        t = _tt(ch); return code.get(t[0][1]) if len(t) == 1 and t[0][0] == 'g' else None
    tl, uiw, uskip = uiwide.build(uit, _code, lambda ch: W.get(_code(ch), 8))
    texts = b''.join(bytes([len(kb), len(vb)]) + kb + vb for kb, vb in tl)
    print('jplang: %d menu texts in kana (%d stay English)' % (len(tl), len(uskip)))
    hdr = b'LKLG' + struct.pack('>HHHHHH', 4, len(strs), len(nm), 0, len(gl), len(tl)) + b'\0\0\0\0'   # version 4: 16-bit names; u32 trailer offset 0 (no Korean menu trailer)
    bad = [n for n in nm if not (0 <= n[0] < 256 and 0 <= n[1] < 256 and 0 <= n[3] < 256)]; assert not bad, bad[:5]
    data = hdr + b''.join(struct.pack('>HIH', *s) for s in strs) + b''.join(struct.pack('>BBIB', *n) for n in nm)
    data += b''.join(struct.pack('>H', c) + lb.pack(r) + bytes(8) for c, r in gl) + texts + bytes(blob)
    if tl: data += uiw + uiwide.footer(len(data))   # LK_UIWIDE v1
    open(target, 'wb').write(data)
    idx.append('ja\tJapanese'); open(idxf, 'w', encoding='utf-8').write('\n'.join(idx) + '\n')
    import modlayer   # MOD LAYER: report of refused own texts + the .modded mark (tools/modlayer.py sync rebuilds ja when the mod changes)
    mk = os.path.join(out, 'ja.modded')
    if modlayer.build_has_mod('ja'):
        modlayer.save_report('ja', modbad); open(mk, 'w').write(modlayer.lang_mod_path('ja') + '\n' + modlayer.mod_hash('ja') + '\n')
        print('jplang: ja: %d texts from the mod %s, %d refused' % (nmod, modlayer.lang_mod_path('ja'), len(modbad)))
        for b_, k_, w_ in modbad: print('  mod text refused (the translation stays):', b_, k_, '-', w_)
    else:
        if os.path.isfile(mk): os.remove(mk)
        modlayer.save_report('ja', [])
    print('jplang: %d Japanese strings (%d stay English: {Item} / {Number} differ), %d names, %d glyphs (highest code $%X) from %s -> %s'
          % (kept, eng, len(nm), len(gl), max(code.values()), name, target))


if __name__ == '__main__':
    main()
