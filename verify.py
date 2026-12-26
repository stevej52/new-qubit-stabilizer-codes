#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""verify.py - check the parameters [[n,k,d]] of a qubit stabilizer code.

A code is a text file with one check (stabilizer generator) per line, written
with the letters I, X, Y, Z.  The program

  1. tests that all checks commute and counts the independent ones (k = n - rank);
  2. PROVES a lower bound on the distance: it shows that no Pauli string of
     weight 1 .. d-1 commutes with all checks (or, when such strings exist,
     that every one of them is a product of checks);
  3. shows the bound is met, with a WITNESS: a string of weight exactly d that
     commutes with all checks and is not a product of checks.

For k = 0 the number d is the least weight of a non-identity product of checks.

Fixed qubits.  If a single-qubit operator P on qubit q is itself a product of
checks, qubit q is "fixed": it carries no information.  Every operator that
commutes with all checks is then I or P on q, and multiplying it by P (a
product of checks) clears q without raising its weight.  So removing the
qubit changes neither k nor the distance.  The program removes fixed qubits
first (when k > 0) and says which ones.

Method for step 2.  A string E of weight at most t commutes with all checks
exactly when its syndrome is zero.  Split E into two parts A and B on disjoint
qubits, with weights at most a and b, a + b = t, a - b = 0 or 1.  Then A and B
have the same syndrome.  So it is enough to list the syndromes of all strings
of weight at most b, sort them, and look for (i) two equal entries and (ii) an
entry equal to the syndrome of a string of weight b + 1.  The search is exact
and uses no symmetry of the code.  Needs Python 3.8+ and NumPy.

  python verify.py codes/code_32_9_8.txt        n, k, d are read from the file name
  python verify.py FILE --d 8                   state the distance to test
  python verify.py FILE --witness "Z0 Y1 X8"    test a given witness (qubits count from 0)
  python verify.py --all                        every row of codes.csv
  python verify.py --selftest                   textbook codes and false claims
"""
import argparse, csv, itertools, math, os, re, sys, time
import numpy as np

CHUNK = 1 << 24          # syndromes handled at a time
LIGHT_LIMIT = 20000      # light commuting strings examined before giving up


class OutOfReach(Exception):
    pass


def read_checks(path):
    rows = [ln.strip().upper() for ln in open(path) if ln.strip() and not ln.lstrip().startswith("#")]
    if not rows or any(len(r) != len(rows[0]) or set(r) - set("IXYZ") for r in rows):
        raise ValueError("expected lines of equal length made of I, X, Y, Z")
    return rows


def to_vec(pauli):
    """A Pauli string as an integer: bit i for an X part on qubit i, bit n+i for a Z part."""
    n, v = len(pauli), 0
    for i, c in enumerate(pauli):
        if c in "XY": v |= 1 << i
        if c in "ZY": v |= 1 << (n + i)
    return v


def letter(v, i, n):
    return "IXZY"[(v >> i & 1) + 2 * (v >> (n + i) & 1)]


def commute(a, b, n):
    mask = (1 << n) - 1
    return bin(((a & mask) & (b >> n)) ^ ((a >> n) & (b & mask))).count("1") % 2 == 0


def reduce(v, basis):
    """v reduced by a basis: zero exactly when v is a product of the basis elements."""
    while v:
        h = v.bit_length() - 1
        if h not in basis: return v
        v ^= basis[h]
    return 0


def span_basis(vecs):
    basis = {}
    for v in vecs:
        v = reduce(v, basis)
        if v: basis[v.bit_length() - 1] = v
    return basis


def sparse_to_vec(items, n):
    """[(qubit, letter), ...] as an integer; repeated qubits multiply."""
    v = 0
    for q, c in items:
        if c in "XY": v ^= 1 << q
        if c in "ZY": v ^= 1 << (n + q)
    return v


def weight(v, n):
    return sum(letter(v, i, n) != "I" for i in range(n))


def show(v, n):
    return " ".join("%s%d" % (letter(v, i, n), i) for i in range(n) if letter(v, i, n) != "I")


def parse_witness(text, n):
    text = text.strip().upper()
    if re.fullmatch("[IXYZ]+", text) and len(text) == n: return to_vec(text)
    return sparse_to_vec([(int(m.group(2)), m.group(1)) for m in re.finditer(r"([XYZ])(\d+)", text)], n)


class Search:
    """Exact search for the strings of low weight that commute with all checks."""

    def __init__(self, vecs, n, d, max_gb):
        self.n, self.b = n, (d - 1) // 2
        b = self.b
        if len(vecs) > 64: vecs = list(span_basis(vecs).values())
        if len(vecs) > 64: raise OutOfReach("more than 64 independent checks")
        need = sum(math.comb(n, w) * 3 ** w for w in range(b + 1)) * 8 * 2.2 / 2 ** 30
        if need > max_gb: raise OutOfReach("about %.0f GB of memory needed; see --max-gb" % need)
        # syndrome of X, Z, Y on each qubit: bit j is set when it anticommutes with check j
        self.S1 = S1 = np.zeros((n, 3), np.uint64)
        for i in range(n):
            sx = sum(1 << j for j, g in enumerate(vecs) if g >> (n + i) & 1)
            sz = sum(1 << j for j, g in enumerate(vecs) if g >> i & 1)
            S1[i] = (sx, sz, sx ^ sz)
        # full[w]: syndromes of all strings of weight w, grouped by their first qubit;
        # off[w][i]: where the strings whose first qubit is i or later begin.
        self.full, self.off = [np.zeros(1, np.uint64)], [np.zeros(n + 1, np.int64)]
        for w in range(1, b + 1):
            prev, poff = self.full[-1], self.off[-1]
            o = np.zeros(n + 1, np.int64)
            o[1:] = np.cumsum([3 * (len(prev) - poff[i + 1]) for i in range(n)])
            cur = np.empty(int(o[n]), np.uint64)
            for i in range(n):
                tail = prev[poff[i + 1]:]
                if len(tail): cur[o[i]:o[i + 1]] = (S1[i][:, None] ^ tail[None, :]).ravel()
            self.full.append(cur); self.off.append(o)
        self.table = np.concatenate(self.full); self.table.sort()

    def unrank(self, w, idx):
        """The string behind entry idx of full[w], as a list of (qubit, letter)."""
        items = []
        while w > 0:
            i = int(np.searchsorted(self.off[w], idx, side="right")) - 1
            tl = len(self.full[w - 1]) - int(self.off[w - 1][i + 1])
            p, rest = divmod(int(idx - self.off[w][i]), tl)
            items.append((i, "XZY"[p]))
            idx = int(self.off[w - 1][i + 1]) + rest; w -= 1
        return items

    def strings_with(self, s):
        """All strings of weight at most b whose syndrome is s."""
        return [self.unrank(w, int(j)) for w in range(self.b + 1) for j in np.nonzero(self.full[w] == s)[0]]

    def needles(self, e):
        """Syndromes of all strings of weight b + e, in pieces: (first e qubits, their letters, start, array)."""
        n, b = self.n, self.b
        for qs in itertools.combinations(range(n), e):
            start = int(self.off[b][qs[-1] + 1]); tail = self.full[b][start:]
            for ps in itertools.product(range(3), repeat=e) if len(tail) else ():
                c = np.uint64(0)
                for q, p in zip(qs, ps): c ^= self.S1[q, p]
                for s in range(0, len(tail), CHUNK):
                    yield qs, ps, start + s, c ^ tail[s:s + CHUNK]

    def matches(self, e):
        """Every pair A (weight b + e), B (weight at most b) with equal syndromes: yields the product A.B."""
        for qs, ps, start, arr in self.needles(e):
            srt = np.sort(arr)
            pos = np.minimum(np.searchsorted(self.table, srt), len(self.table) - 1)
            for s in np.unique(srt[self.table[pos] == srt]):
                for j in np.nonzero(arr == s)[0]:
                    a = [(q, "XZY"[p]) for q, p in zip(qs, ps)] + self.unrank(self.b, start + int(j))
                    for bb in self.strings_with(s):
                        yield sparse_to_vec(a + bb, self.n)

    def light(self, t):
        """All non-identity strings of weight at most t with zero syndrome (None if there are too many)."""
        found = set()
        tb = self.table
        for s in np.unique(tb[1:][tb[1:] == tb[:-1]]):                 # two strings of weight <= b agree
            for a, bb in itertools.combinations(self.strings_with(s), 2):
                found.add(sparse_to_vec(a + bb, self.n))
                if len(found) > LIGHT_LIMIT: return None
        if t % 2:                                                       # weight b + 1 against weight <= b
            for v in self.matches(1):
                found.add(v)
                if len(found) > LIGHT_LIMIT: return None
        found.discard(0)
        return sorted(found, key=lambda v: weight(v, self.n))


def check_code(path, d=None, witness=None, max_gb=6.0, out=print):
    """Return True when [[n,k,d]] is confirmed.  d defaults to the number in the file name."""
    t0 = time.time()
    name = os.path.basename(path)
    m = re.search(r"(\d+)_(\d+)_(\d+)", name)
    rows = read_checks(path)
    n = len(rows[0])
    vecs = [to_vec(r) for r in rows]
    ok_comm = all(commute(a, b, n) for a, b in itertools.combinations(vecs, 2))
    basis = span_basis(vecs)
    k = n - len(basis)
    out("%s\n  n = %d, checks = %d, independent = %d, k = %d; all checks commute: %s"
        % (name, n, len(rows), len(basis), k, "yes" if ok_comm else "NO"))
    if not ok_comm:
        out("  VERDICT: NOT A STABILIZER CODE"); return False
    if m and (int(m.group(1)), int(m.group(2))) != (n, k):
        out("  VERDICT: FILE NAME SAYS [[%s,%s]], THE MATRIX GIVES [[%d,%d]]" % (m.group(1), m.group(2), n, k)); return False
    if d is None:
        if not m: raise ValueError("give the distance with --d")
        d = int(m.group(3))

    # ---- fixed qubits: remove them (see the note at the top); keep[] lists the qubits that stay
    fixed, small = {}, list(vecs)
    if k > 0:
        for q in range(n):
            for c in "XZY":
                p = sparse_to_vec([(q, c)], n)
                if reduce(p, basis) == 0:
                    fixed[q] = c
                    small = [g ^ p if letter(g, q, n) != "I" else g for g in small]
                    break
    keep = [q for q in range(n) if q not in fixed]
    n2 = len(keep)
    small = [to_vec("".join(letter(g, q, n) for q in keep)) for g in small]
    small = [g for g in small if g]
    basis2 = span_basis(small)
    if fixed:
        out("  fixed qubits (a single-qubit operator there is a product of checks): %s"
            % ", ".join("%s%d" % (c, q) for q, c in sorted(fixed.items())))
        out("  removing them changes neither k nor the distance: testing the [[%d,%d]] code on the other qubits"
            % (n2, n2 - len(basis2)))
        assert n2 - len(basis2) == k

    def lift(v):                      # a string on the kept qubits, written on all n qubits
        return sparse_to_vec([(keep[i], letter(v, i, n2)) for i in range(n2) if letter(v, i, n2) != "I"], n)

    try:
        search = Search(small, n2, d, max_gb)
    except OutOfReach as why:
        out("  VERDICT: OUT OF REACH of this program (%s)" % why); return False

    # ---- lower bound: every commuting string of weight 1 .. d-1
    light = search.light(d - 1)
    if light is None:
        out("  VERDICT: NOT DECIDED (more than %d light commuting strings)" % LIGHT_LIMIT); return False
    logical = [v for v in light if k == 0 or reduce(v, basis2)]
    if logical:
        v = lift(logical[0])
        out("  a string of weight %d commutes with all checks%s: %s"
            % (weight(v, n), "" if k == 0 else " and is not a product of checks", show(v, n)))
        out("  VERDICT: DISTANCE %d REFUTED" % d); return False
    if light:
        out("  lower bound: %d strings of weight 1..%d commute with all checks, every one a product of checks"
            "  ->  distance >= %d (degenerate code)" % (len(light), d - 1, d))
    else:
        out("  lower bound: no string of weight 1..%d commutes with all checks  ->  distance >= %d" % (d - 1, d))

    # ---- upper bound: a witness of weight exactly d, tested on the code as given
    if witness is None:
        for v in search.matches(d - 2 * search.b):
            if v and (k == 0 or reduce(v, basis2)): witness = lift(v); break
        if witness is None:
            out("  VERDICT: DISTANCE IS ABOVE %d (no witness of that weight exists)" % d); return False
    elif isinstance(witness, str):
        witness = parse_witness(witness, n)
    wt = weight(witness, n)
    good = wt == d and all(commute(witness, g, n) for g in vecs) and (k == 0 or reduce(witness, basis) != 0)
    out("  witness of weight %d: %s\n    commutes with all checks and is %s: %s  ->  distance <= %d"
        % (wt, show(witness, n), "not the identity" if k == 0 else "not a product of checks",
           "yes" if good else "NO", d))
    out("  VERDICT: [[%d,%d,%d]] %s   (%.1f s)" % (n, k, d, "CONFIRMED" if good else "WITNESS REJECTED", time.time() - t0))
    return good


STEANE = ["IIIXXXX", "IXXIIXX", "XIXIXIX", "IIIZZZZ", "IZZIIZZ", "ZIZIZIZ"]
RING5 = ["XZIIZ", "ZXZII", "IZXZI", "IIZXZ", "ZIIZX"]
SELFTEST = [  # name, checks, distance to test, expected result
    ("five-qubit code [[5,1,3]]", ["XZZXI", "IXZZX", "XIXZZ", "ZXIXZ"], 3, True),
    ("Steane code [[7,1,3]]", STEANE, 3, True),
    ("Steane code, FALSE claim of distance 4", STEANE, 4, False),
    ("Steane code with a fixed qubit [[8,1,3]]", [r + "I" for r in STEANE] + ["IIIIIIIZ"], 3, True),
    ("Steane code with a fixed qubit, FALSE claim of distance 4", [r + "I" for r in STEANE] + ["IIIIIIIZ"], 4, False),
    ("Shor code [[9,1,3]] (degenerate)", ["ZZIIIIIII", "IZZIIIIII", "IIIZZIIII", "IIIIZZIII", "IIIIIIZZI",
                                           "IIIIIIIZZ", "XXXXXXIII", "IIIXXXXXX"], 3, True),
    ("Shor code, FALSE claim of distance 4", ["ZZIIIIIII", "IZZIIIIII", "IIIZZIIII", "IIIIZZIII", "IIIIIIZZI",
                                               "IIIIIIIZZ", "XXXXXXIII", "IIIXXXXXX"], 4, False),
    ("[[4,2,2]]", ["XXXX", "ZZZZ"], 2, True),
    ("five-qubit ring graph state [[5,0,3]]", RING5, 3, True),
    ("five-qubit ring graph state, FALSE claim of 4", RING5, 4, False),
    ("checks that do not commute", ["XXI", "ZII"], 1, False),
]


def main():
    ap = argparse.ArgumentParser(description="Check [[n,k,d]] of a qubit stabilizer code.")
    ap.add_argument("file", nargs="?"); ap.add_argument("--d", type=int)
    ap.add_argument("--witness"); ap.add_argument("--max-gb", type=float, default=6.0)
    ap.add_argument("--all", action="store_true"); ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    if a.selftest:
        import tempfile
        bad = 0
        for name, rows, d, expect in SELFTEST:
            with tempfile.TemporaryDirectory() as tmp:
                p = os.path.join(tmp, "selftest.txt")
                with open(p, "w") as fh: fh.write("\n".join(rows) + "\n")
                print("# " + name); got = check_code(p, d)
                print("  as expected: %s\n" % ("yes" if got == expect else "NO")); bad += got != expect
        print("SELF-TEST PASSED" if not bad else "SELF-TEST FAILED"); sys.exit(1 if bad else 0)
    if a.all:
        bad = 0
        with open(os.path.join(here, "codes.csv"), newline="") as fh: table = list(csv.DictReader(fh))
        for row in table:
            bad += not check_code(os.path.join(here, row["file"]), int(row["d"]), row["witness"], a.max_gb)
            print()
        print("ALL %d CONFIRMED" % len(table) if not bad else "%d NOT CONFIRMED" % bad); sys.exit(1 if bad else 0)
    if not a.file: ap.error("give a file, --all or --selftest")
    sys.exit(0 if check_code(a.file, a.d, a.witness, a.max_gb) else 1)


if __name__ == "__main__":
    main()
