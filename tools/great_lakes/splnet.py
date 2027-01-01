"""Reading and writing gfx/map/spline_network/spline_network.splnet (the roads, railways and naval lanes).

Worked out 2026-12-05 on the 1.15.3 file (Paradox binary script, little-endian, 2-byte tokens):
  0x01 '='  0x03 '{'  0x04 '}'  0x14 u32  0x029c u64  0x0d f32 (other value types are not used in this file).
  Top level:
    238 = 4                         (format version)
    1114 = { anchors strips lookups }  (the three counts below)
    1524 = { { 11 = u32 id  76 = { f32 x  f32 z } } ... }       anchors, sorted by id; z counted from the
                                                              BOTTOM of the map, as in the locator files
    1525 = { { 11 = u64 id  1527 = { u32 anchor ... } } ... }   strips, sorted by id; id = index * 256 + type
    1526 = { { 11 = u64 key  1525 = { u64 strip id ... } } ... } lookup from a pair of end anchors to the
                                                              strip(s) between them, sorted by key;
                                                              key = high << 35 | low << 6 | type
  Types (gfx/map/spline_network/spline_types): 0 dirt road, 1 railway, 2 naval route (sea zone to sea
  zone), 3 coastal naval route (port to sea zone).
  Anchor ids: state * 100 + k for land road ends; 1 << 23 | state * 100 for naval ends (a sea state's
  hub, which sits on its sea_from_spline point in naval_network.txt, or a land state's port, which sits on
  its port picture); in-between points are 1 << 28 | counter (roads) or 1 << 28 | 1 << 23 | counter
  (naval). A strip runs from its lower end anchor id to the higher one. Ships route along the naval
  strips: a sea with no hub and strips can't be reached ("No naval route exists").
"""

import struct

NAVAL = 1 << 23
MID = 1 << 28
T_NAVAL, T_COASTAL = 2, 3


class SplnetError(Exception):
    pass


def lookup_key(a, b, typ):
    lo, hi = min(a, b), max(a, b)
    return hi << 35 | lo << 6 | typ


class Splnet:
    def __init__(self, data):
        self.anchors = {}  # id -> (x, z)
        self.strips = {}  # id -> [anchor ids]
        self.lookup = {}  # key -> [strip ids]
        self._read(data)

    # ---------- reading ----------

    def _read(self, b):
        self.b, self.i = b, 0
        if self._tok() != 238 or self._tok() != 1:
            raise SplnetError("This isn't a spline network file the editor knows (no version at the start).")
        if self._tok() != 0x0C:
            raise SplnetError("Unexpected version value.")
        self.version = self._un("<i", 4)
        self._expect(1114)
        self._expect(1)
        self._expect(3)
        counts = [self._u32_i() for _ in range(3)]
        self._expect(4)
        self._expect(1524)
        self._expect(1)
        self._expect(3)
        while self._peek() != 4:
            self._expect(3)
            self._expect(11)
            self._expect(1)
            self._expect(0x14)
            aid = self._un("<I", 4)
            self._expect(76)
            self._expect(1)
            self._expect(3)
            self._expect(0x0D)
            x = self._un("<f", 4)
            self._expect(0x0D)
            z = self._un("<f", 4)
            self._expect(4)
            self._expect(4)
            self.anchors[aid] = (x, z)
        self._expect(4)
        self._expect(1525)
        self._expect(1)
        self._expect(3)
        while self._peek() != 4:
            self._expect(3)
            self._expect(11)
            self._expect(1)
            self._expect(0x029C)
            sid = self._un("<Q", 8)
            self._expect(1527)
            self._expect(1)
            self._expect(3)
            pts = []
            while self._peek() != 4:
                self._expect(0x14)
                pts.append(self._un("<I", 4))
            self._expect(4)
            self._expect(4)
            self.strips[sid] = pts
        self._expect(4)
        self._expect(1526)
        self._expect(1)
        self._expect(3)
        while self._peek() != 4:
            self._expect(3)
            self._expect(11)
            self._expect(1)
            self._expect(0x029C)
            key = self._un("<Q", 8)
            self._expect(1525)
            self._expect(1)
            self._expect(3)
            ids = []
            while self._peek() != 4:
                self._expect(0x029C)
                ids.append(self._un("<Q", 8))
            self._expect(4)
            self._expect(4)
            self.lookup[key] = ids
        self._expect(4)
        if self.i != len(b):
            raise SplnetError("The spline file has more after its last list than the editor knows.")
        if counts != [len(self.anchors), len(self.strips), len(self.lookup)]:
            raise SplnetError("The spline file's counts don't match its lists.")
        del self.b

    def _tok(self):
        t = struct.unpack_from("<H", self.b, self.i)[0]
        self.i += 2
        return t

    def _peek(self):
        return struct.unpack_from("<H", self.b, self.i)[0]

    def _expect(self, t):
        got = self._tok()
        if got != t:
            raise SplnetError(f"Unexpected token {got:#x} at byte {self.i - 2} (wanted {t:#x}).")

    def _un(self, f, n):
        v = struct.unpack_from(f, self.b, self.i)[0]
        self.i += n
        return v

    def _u32_i(self):
        t = self._tok()
        if t not in (0x0C, 0x14):
            raise SplnetError(f"Unexpected count token {t:#x}.")
        return self._un("<i" if t == 0x0C else "<I", 4)

    # ---------- writing ----------

    def dump(self):
        out = bytearray()
        H = lambda *t: out.extend(struct.pack("<" + "H" * len(t), *t))
        H(238, 1, 0x0C)
        out += struct.pack("<i", self.version)
        H(1114, 1, 3)
        for n in (len(self.anchors), len(self.strips), len(self.lookup)):
            H(0x0C)
            out += struct.pack("<i", n)
        H(4)
        H(1524, 1, 3)
        for aid in sorted(self.anchors):
            x, z = self.anchors[aid]
            H(3, 11, 1, 0x14)
            out += struct.pack("<I", aid)
            H(76, 1, 3, 0x0D)
            out += struct.pack("<f", x)
            H(0x0D)
            out += struct.pack("<f", z)
            H(4, 4)
        H(4)
        H(1525, 1, 3)
        for sid in sorted(self.strips):
            H(3, 11, 1, 0x029C)
            out += struct.pack("<Q", sid)
            H(1527, 1, 3)
            for a in self.strips[sid]:
                H(0x14)
                out += struct.pack("<I", a)
            H(4, 4)
        H(4)
        H(1526, 1, 3)
        for key in sorted(self.lookup):
            H(3, 11, 1, 0x029C)
            out += struct.pack("<Q", key)
            H(1525, 1, 3)
            for s in self.lookup[key]:
                H(0x029C)
                out += struct.pack("<Q", s)
            H(4, 4)
        H(4)
        return bytes(out)

    # ---------- naval helpers ----------

    @staticmethod
    def naval_id(state_id):
        return NAVAL | int(state_id) * 100

    def next_mid(self, naval=True):
        """A new in-between point id: 1 << 28 | 1 << 23 | n for naval strips, 1 << 28 | n for roads and railways."""
        if naval:
            n = max([a & (NAVAL - 1) for a in self.anchors if a & MID and a & NAVAL] or [0]) + 1
            return MID | NAVAL | n
        n = max([a & (NAVAL - 1) for a in self.anchors if a & MID and not a & NAVAL] or [0]) + 1
        return MID | n

    def retype(self, sid, typ):
        """Change a strip's type (road 0 / railway 1), keeping its route. Returns the new strip id."""
        pts = self.strips.pop(sid)
        new = (sid >> 8) << 8 | typ
        for k in [k for k, v in self.lookup.items() if sid in v]:
            v = [s for s in self.lookup[k] if s != sid]
            if v:
                self.lookup[k] = v
            else:
                del self.lookup[k]
        self.strips[new] = pts
        self.lookup.setdefault(lookup_key(pts[0], pts[-1], typ), []).append(new)
        self.lookup[lookup_key(pts[0], pts[-1], typ)].sort()
        return new

    def next_index(self):
        return max([s >> 8 for s in self.strips] or [-1]) + 1

    def strips_at(self, anchor):
        """Strip ids that start or end at this anchor."""
        return [s for s, pts in self.strips.items() if pts[0] == anchor or pts[-1] == anchor]

    def drop_strip(self, sid):
        pts = self.strips.pop(sid)
        for k in [k for k, v in self.lookup.items() if sid in v]:
            v = [s for s in self.lookup[k] if s != sid]
            if v:
                self.lookup[k] = v
            else:
                del self.lookup[k]
        used = {a for p in self.strips.values() for a in p}
        for a in pts[1:-1]:
            if a not in used:
                self.anchors.pop(a, None)

    def add_strip(self, typ, a, b, mids):
        """A strip of this type from anchor a to anchor b through the (x, z) points mids; the lower id goes
        first, as in the game's file. Returns the strip id."""
        if a > b:
            a, b, mids = b, a, list(reversed(mids))
        ids = []
        for x, z in mids:
            m = self.next_mid(naval=typ not in (0, 1))
            self.anchors[m] = (float(x), float(z))
            ids.append(m)
        sid = self.next_index() << 8 | typ
        self.strips[sid] = [a] + ids + [b]
        self.lookup.setdefault(lookup_key(a, b, typ), []).append(sid)
        return sid
