#!/usr/bin/env python3
"""room_talk.py ROOM [ROOM ...]  -- what the people of a room say, read from the user's ROM (message numbers only, the texts are lang/en_tone.json).
The original: entity dialogue index -> speaker list of the room (RoomDialogueTable $0256D6) -> CharacterScriptTable $025B0E: a text script or code made of a few calls with lists behind them
(HandleProgressDependentDialogue $0252B0 = (story stage, script) pairs; CheckFlagAndDisplayMessage $025D96, SetFlagBitOnTalking $025DB8, HandleYesNoPrompt $025DEA).  Text scripts: words at $0277F6:
bits 0..12 what to do, $2000 = last word, $4000 = the box is cleared.  Taken is the FIRST visit: the first entry of every stage list, flags not set.
read(rom, room) -> {dialogue index: {"lines": [...], "yes": [...], "no": [...], "again": [...], "item": id, "odd": note}}; shop(rom, room) -> the entry of ShopTable (texts, price factors)"""
import json, os, struct, sys
ROM = os.environ.get("R_ROM") or os.path.expanduser("~/Documents/NonSteamGames/landstalker/landstalker.md")
ROOMS, CHARS, SCRIPT, MSG0 = 0x256D6, 0x25B0E, 0x277F6, 0x4D
SECOND = {}      # the second line of the story (GetFlagProgress: word 1xx of a stage list -> flag number): only area klein fills it (257: 20.0, 258: 42.2, 259: 42.4), for the others the list is read as before

class Talk:
    def __init__(self, rom, stage=None, flags=None): self.flags = flags; self.asked = []; self.marks = []; self.rom = rom; self.stage = stage; self.calls = {0x252B0: "stage", 0x25D96: "flag", 0x25DEA: "ask"}; self.calls[self.find_settalk()] = "once"; self.odd = []
    def w(self, a): return self.rom[a] << 8 | self.rom[a + 1]
    def s(self, a): return struct.unpack(">h", self.rom[a:a + 2])[0]
    def find_settalk(self):                                  # the routine between the two: movem.l d0/a0,-(sp) starts each of them
        a = 0x25D98
        while self.rom[a:a + 4] != self.rom[0x25D96:0x25D9A]: a += 2
        return a
    def speakers(self, room):
        a = ROOMS
        while self.w(a) < 0x8000:
            h = self.w(a); n = h >> 11; a += 2
            if h & 0x7FF == room:
                out = []
                for i in range(n): v = self.w(a + 2 * i); out += [(v & 0x7FF) + k for k in range(max(1, v >> 11))]
                return out
            a += 2 * n
        return []
    def text(self, a):
        """a text script from address a: message numbers"""
        r = {"lines": []}
        for _ in range(24):
            v = self.w(a); a += 2
            if v & 0x8000: r["lines"].append("%04X" % ((v & 0x1FFF) + MSG0))
            elif v & 0x1C00 == 0x0400: r["item"] = v & 0x3FF
            elif v & 0x1C00 == 0x1400: r.setdefault("set", []).append("%d.%d" % ((v & 0x3FF) >> 3, v & 7))      # story flag this line sets
            elif v & 0x1C00 == 0x1C00: r.setdefault("act", []).append(v & 0x3FF)
            if v & 0x2000: break
        return r
    def cmd(self, base, v, deep=0):
        """script word v of a list that starts at base"""
        return self.text(base + v - 1) if v & 1 else self.code(base + (v - 0x10000 if v & 0x8000 else v), deep + 1)
    def code(self, a, deep=0):
        r = {"lines": []}
        def add(q):
            for k, v in q.items():
                if k == "lines": r["lines"] += v
                elif k not in r: r[k] = v
        for _ in range(12):
            op = self.w(a)
            if op == 0x4E75 or deep > 6: break
            if op == 0x6100 or op == 0x4EB9:
                to = a + 2 + self.s(a + 2) if op == 0x6100 else struct.unpack(">I", self.rom[a + 2:a + 6])[0]; b = a + (4 if op == 0x6100 else 6); kind = self.calls.get(to)
                if kind == "stage":
                    L = []; c = b
                    while self.w(c) != 0xFFFF: L.append((self.w(c), self.w(c + 2))); c += 4
                    r["stages"] = [q[0] for q in L]
                    if SECOND and self.flags is not None and any(q[0] in SECOND for q in L):      # the last entry that holds counts
                        self.asked += [SECOND[q[0]] for q in L if q[0] in SECOND and q[0] != 257 and SECOND[q[0]] not in self.asked]; ok = [q for q in L if (q[0] <= (self.stage or 0) if q[0] < 256 else q[0] == 257 and (self.stage or 0) >= 20 or SECOND.get(q[0]) in self.flags)]; L = ok[-1:] or L[:1]
                    elif self.stage is not None and L: L = L[max([i for i, q in enumerate(L) if q[0] <= self.stage] or [0]):]      # the story has got further here
                    for i, (st, v) in enumerate(L):                    # a first entry that only starts a scene (no scenes in the remake yet): what he says afterwards
                        q = self.cmd(b, v, deep)
                        if q["lines"] or q.get("again") or {57} & set(q.get("act", [])) or self.marks and "act" in q or i == len(L) - 1:
                            if not q["lines"] and "again" in q: q["lines"] = q.pop("again")
                            if i: r["later"] = st
                            add(q); break
                    break
                if kind in ("flag", "once") and self.flags is not None:      # as it stands with these flags set (numbers = byte * 8 + bit); asked = flags that matter, marks = flags this talk sets
                    n = self.w(b); up = n in self.flags; self.asked += [n] if n not in self.asked else []
                    if kind == "once" and not up: self.marks.append(n)
                    add(self.cmd(b, self.w(b + (2 if up == (kind == "flag") else 4)), deep)); a = b + 6; continue
                if kind == "flag": add(self.cmd(b, self.w(b + 4), deep)); a = b + 6; continue
                if kind == "once":
                    add(self.cmd(b, self.w(b + 2), deep)); again = self.cmd(b, self.w(b + 4), deep)
                    if again["lines"]: r["again"] = again["lines"]
                    a = b + 6; continue
                if kind == "ask":
                    add(self.cmd(b, self.w(b), deep)); y, n = self.cmd(b, self.w(b + 2), deep), self.cmd(b, self.w(b + 4), deep); r["yes"], r["no"] = y["lines"], n["lines"]
                    for k in ("yes", "no"):
                        q = y if k == "yes" else n
                        if "act" in q: r[k + "_act"] = q["act"]
                        if "set" in q: r[k + "_set"] = q["set"]
                    a = b + 6; continue
                r["odd"] = "call $%06X at $%06X" % (to, a); break
            if op == 0x4E41: add(self.cmd(a + 2, self.w(a + 2), deep)); a += 4; continue      # trap #1: run the script word behind it
            if op == 0x6000: a = a + 2 + self.s(a + 2); continue
            if op >> 8 == 0x60: d = op & 255; a = a + 2 + (d - 256 if d > 127 else d); continue
            r["odd"] = "code $%04X at $%06X" % (op, a); break
        return r
    def character(self, c):
        v = self.w(CHARS + 2 * c)
        return self.cmd(CHARS, v)

def read(rom, room, stage=None):
    t = Talk(rom, stage); return {d: dict(t.character(c), who=c) for d, c in enumerate(t.speakers(room))}

def variants(rom, room, stage):
    """{dialogue: {lines, yes, no, act, item, once: flags it sets, alt: [[flags that are set], entry] ..}}: every combination of the single flags the talk asks for ('already spoken to', 'has it already')"""
    KEEP = ("lines", "yes", "no", "act", "item", "set", "yes_set", "no_set"); out = {}; name = lambda n: "%d.%d" % (n >> 3, n & 7)
    def one(c, F): t = Talk(rom, stage, frozenset(F)); r = t.character(c); e = {k: v for k, v in r.items() if k in KEEP}; e.update({"once": [name(n) for n in t.marks]} if t.marks else {}); return e, t.asked
    for d, c in enumerate(Talk(rom).speakers(room)):
        e, seen = one(c, ()); todo = list(seen); done = [()]
        while todo and len(seen) <= 4:                                    # a set flag may lead to a question about the next one
            n = todo.pop(0); more = [q + (n,) for q in done]; done += more
            for F in more:
                for m in one(c, F)[1]:
                    if m not in seen: seen.append(m); todo.append(m)
        alt = [[[name(n) for n in F], one(c, F)[0]] for F in sorted(done, key=len, reverse=True) if F]
        if any(v != e for _, v in alt): e["alt"] = alt
        out[d] = e
    return out

if __name__ == "__main__":
    rom = open(ROM, "rb").read(); T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "landstalker", "lang", "en_tone.json")))["strings"]
    for n in map(int, sys.argv[1:] or ["616"]):
        for d, e in read(rom, n).items():
            print(n, d, "who $%X" % e["who"], {k: v for k, v in e.items() if k not in ("lines", "who")}); [print("      ", i, T.get(i, {}).get("t", "?").replace("{SoftNewLine}", " ").replace("{Speaker}", "").replace("{WaitInput}", "")[:150]) for i in e["lines"] + e.get("yes", []) + e.get("no", [])]
