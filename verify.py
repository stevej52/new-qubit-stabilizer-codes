#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""verify.py - check the parameters [[n,k,d]] of a qubit stabilizer code.

A code is a text file with one check (stabilizer generator) per line, written
with the letters I, X, Y, Z.  The program

  1. tests that all checks commute and counts the independent ones (k = n - rank);
  2. PROVES a lower bound on the distance: it shows that no Pauli string of
     weight 1 .. d-1 commutes with all checks (or, when such strings exist,
     that every one of them is a product of checks);
  3. shows the bound is met, with a WITNESS: a non-identity string of weight
     exactly d that commutes with all checks and, when k > 0, is not a product
     of checks.

For k = 0 the number d is the least weight of a non-identity product of checks.

Fixed qubits.  If a nonidentity single-qubit Pauli P on q is a product of
checks, every commuting Pauli string has I or P on q.  In the latter case,
multiplying by P clears q and lowers the weight by one.  When k > 0, removing
a fixed qubit preserves k and the distance.  The program removes such qubits
before searching and lists them.  When k = 0, nothing is removed.  If a
single-qubit check exists, the state has distance 1.

Method for step 2.  A string E of weight at most t commutes with all checks
exactly when its syndrome is zero.  Split E into two parts A and B on disjoint
qubits, with weights at most a and b, a + b = t, a - b = 0 or 1.  Then A and B
have the same syndrome.  So it is enough to list the syndromes of all strings
of weight at most b, sort them, and look for (i) two equal entries and, when t
is odd, (ii) an entry equal to the syndrome of a string of weight b + 1.  The
search is exact and uses no symmetry of the code.  Needs Python 3.8+ and NumPy.

Signs.  The file format has no signs, and none are needed: n, k and d do not
depend on them, and independent commuting checks can always be given signs
that agree with one another.

Verdicts.  For one file, only CONFIRMED exits with code 0.  Blank lines
and lines beginning with # after leading whitespace are ignored.  After
trimming and uppercasing, at least one row must remain, and the rows must
have equal length and use only I, X, Y and Z.  Otherwise the verdict is
BAD INPUT.  After command-line, matrix and file-name checks pass, BAD INPUT
also covers an integer distance outside 1 .. n, an unreadable or identity
witness, an out-of-range qubit or a repeated qubit.  --selftest and --all
exit with code 0 when everything they test comes out as it should.

  python verify.py codes/code_32_9_8.txt        n, k, d are read from the file name
  python verify.py FILE --d 8                   state the distance to test
  python verify.py FILE --witness "Z0 Y1 X8"    test a given witness (qubits count from 0)
  python verify.py --all                        every row of codes.csv (see check_all below)
  python verify.py --selftest                   textbook codes, false claims and bad input
"""
import argparse, csv, hashlib, io, itertools, math, os, re, sys, tempfile, time
import numpy as np

CHUNK = 1 << 24          # syndromes handled at a time
LIGHT_LIMIT = 20000      # light commuting strings examined before giving up


class OutOfReach(Exception):
    pass


def read_checks(path, raw=None):
    with (open(path) if raw is None else io.TextIOWrapper(io.BytesIO(raw))) as fh:
        rows = [ln.strip().upper() for ln in fh if ln.strip() and not ln.lstrip().startswith("#")]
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
    """A witness as an integer.  Either one letter per qubit (exactly n letters), or a list such
    as "Z0 Y1 X8" with every qubit from 0 to n-1 named at most once.  Anything else is refused:
    a qubit outside the code must never be accepted, because it would not count towards the
    weight and would make any string look independent of the checks."""
    text = text.strip().upper()
    if re.fullmatch("[IXYZ]+", text):
        if len(text) != n: raise ValueError("the witness has %d letters, the code has %d qubits" % (len(text), n))
        return to_vec(text)
    items, seen = [], set()
    for tok in re.split(r"[\s,]+", text):
        m = re.fullmatch(r"([XYZ])([0-9]+)", tok)
        if not m: raise ValueError("cannot read %r in the witness" % tok)
        q = int(m.group(2))
        if q >= n: raise ValueError("the witness names qubit %d; the qubits are 0 to %d" % (q, n - 1))
        if q in seen: raise ValueError("the witness names qubit %d twice" % q)
        seen.add(q); items.append((q, m.group(1)))
    return sparse_to_vec(items, n)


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

    def light(self, t, harmful=lambda v: False):
        """All non-identity strings of weight at most t with zero syndrome (None if there are too many).
        The search stops at the first string for which harmful() is true and returns that one alone:
        one such string is enough to refute a claimed distance."""
        tb = self.table

        def every():
            for s in np.unique(tb[1:][tb[1:] == tb[:-1]]):             # two strings of weight <= b agree
                for a, bb in itertools.combinations(self.strings_with(s), 2):
                    yield sparse_to_vec(a + bb, self.n)
            if t % 2:                                                   # weight b + 1 against weight <= b
                yield from self.matches(1)

        found = set()
        for v in every():
            if not v: continue
            if harmful(v): return [v]
            found.add(v)
            if len(found) > LIGHT_LIMIT: return None
        return sorted(found, key=lambda v: weight(v, self.n))


def examine(path, d=None, witness=None, max_gb=6.0, out=print):
    """The verdict on [[n,k,d]] in a word or two; CONFIRMED is the only positive one.
    d defaults to the number in the file name."""
    return _examine(path, d, witness, max_gb, out, None)


def _examine(path, d, witness, max_gb, out, raw):
    t0 = time.time()
    name = os.path.basename(path)
    m = re.search(r"(\d+)_(\d+)_(\d+)", name)
    try:
        rows = read_checks(path, raw)
    except (OSError, ValueError) as why:
        out("%s\n  VERDICT: BAD INPUT (%s)" % (name, why)); return "BAD INPUT"
    n = len(rows[0])
    vecs = [to_vec(r) for r in rows]
    ok_comm = all(commute(a, b, n) for a, b in itertools.combinations(vecs, 2))
    basis = span_basis(vecs)
    k = n - len(basis)
    out("%s\n  n = %d, checks = %d, independent = %d, k = %d; all checks commute: %s"
        % (name, n, len(rows), len(basis), k, "yes" if ok_comm else "NO"))
    if not ok_comm:
        out("  VERDICT: NOT A STABILIZER CODE"); return "NOT A STABILIZER CODE"
    if m and (int(m.group(1)), int(m.group(2))) != (n, k):
        out("  VERDICT: FILE NAME SAYS [[%s,%s]], THE MATRIX GIVES [[%d,%d]]" % (m.group(1), m.group(2), n, k))
        return "NAME MISMATCH"
    if d is None:
        if not m:
            out("  VERDICT: BAD INPUT (give the distance to test with --d)"); return "BAD INPUT"
        d = int(m.group(3))

    # ---- the claim itself must make sense before anything is computed
    if not 1 <= d <= n:
        out("  VERDICT: BAD INPUT (the distance to test must be from 1 to n = %d; got %d)" % (n, d)); return "BAD INPUT"
    if isinstance(witness, str):
        try:
            witness = parse_witness(witness, n)
        except ValueError as why:
            out("  VERDICT: BAD INPUT (%s)" % why); return "BAD INPUT"
    if witness is not None and not 0 < witness < 1 << (2 * n):
        out("  VERDICT: BAD INPUT (the witness must be a non-identity string on the %d qubits)" % n); return "BAD INPUT"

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
        out("  VERDICT: OUT OF REACH of this program (%s)" % why); return "OUT OF REACH"

    # ---- lower bound: every commuting string of weight 1 .. d-1
    light = search.light(d - 1, (lambda v: True) if k == 0 else (lambda v: reduce(v, basis2) != 0))
    if light is None:
        out("  VERDICT: NOT DECIDED (more than %d light commuting strings)" % LIGHT_LIMIT); return "NOT DECIDED"
    logical = [v for v in light if k == 0 or reduce(v, basis2)]
    if logical:
        v = lift(logical[0])
        out("  a string of weight %d commutes with all checks%s: %s"
            % (weight(v, n), "" if k == 0 else " and is not a product of checks", show(v, n)))
        out("  VERDICT: DISTANCE %d REFUTED" % d); return "REFUTED"
    if d == 1:
        out("  lower bound: nothing to prove for distance 1")
    elif light:
        out("  lower bound: %d strings of weight 1..%d commute with all checks, every one a product of checks"
            "  ->  distance >= %d (degenerate code)" % (len(light), d - 1, d))
    else:
        out("  lower bound: no string of weight 1..%d commutes with all checks  ->  distance >= %d" % (d - 1, d))

    # ---- upper bound: a witness of weight exactly d, tested on the code as given
    if witness is None:
        for v in search.matches(d - 2 * search.b):
            if v and (k == 0 or reduce(v, basis2)): witness = lift(v); break
        if witness is None:
            out("  VERDICT: DISTANCE IS ABOVE %d (no witness of that weight exists)" % d); return "ABOVE"
    wt = weight(witness, n)
    comm = all(commute(witness, g, n) for g in vecs)
    free = k == 0 or reduce(witness, basis) != 0      # for k = 0 any non-identity commuting string will do
    good = wt == d and comm and free
    yn = lambda x: "yes" if x else "NO"
    out("  witness of weight %d: %s\n    weight is %d: %s; commutes with all checks: %s; %s: %s%s"
        % (wt, show(witness, n), d, yn(wt == d), yn(comm),
           "is not the identity" if k == 0 else "is not a product of checks", yn(free),
           "  ->  distance <= %d" % d if good else ""))
    verdict = "CONFIRMED" if good else "WITNESS REJECTED"
    out("  VERDICT: [[%d,%d,%d]] %s   (%.1f s)" % (n, k, d, verdict, time.time() - t0))
    return verdict


def check_code(path, d=None, witness=None, max_gb=6.0, out=print):
    """True when [[n,k,d]] is confirmed, False for every other verdict."""
    return examine(path, d, witness, max_gb, out) == "CONFIRMED"


def check_all(here, max_gb=6.0):
    """Every row of codes.csv, after the list itself has been checked.

    The list: codes.csv has exactly the ten expected columns and at least one row; every row is
    ten fields wide and has a nonblank witness; every row names a file "codes/code_n_k_d.txt" with its own n, k, d;
    no file is named twice; the folder codes/ holds exactly the files named, and nothing else;
    the SHA-256 of every file is the one in the row.  Any fault there: BAD INPUT, nothing is run.
    For each row, test the distance and stored witness against the same bytes
    that were hashed. Later changes on disk do not affect these checks.

    NOT checked: the columns table_lower, table_upper, min_weight_count and kind; SHA256SUMS.txt;
    and whether a code is missing from the folder and the list alike (compare with SHA256SUMS.txt
    or with the archived release for that).  Returns 1 on a list error, otherwise the number of failed rows."""
    from pathlib import Path
    root = Path(here).resolve()
    folder = root / "codes"
    columns = "n k d table_lower table_upper file sha256 min_weight_count kind witness".split()
    try:
        if folder.is_symlink() or folder.resolve(strict=True) != folder:
            raise ValueError("codes/ must be a folder inside the release, not a link")
        files = {}
        for entry in folder.iterdir():
            if (entry.is_symlink() or not entry.is_file()
                    or not re.fullmatch(r"code_[0-9]+_[0-9]+_[0-9]+\.txt", entry.name)):
                raise ValueError("unexpected entry in codes/: %r" % entry.name)
            files["codes/" + entry.name] = entry
        with (root / "codes.csv").open(encoding="utf-8-sig", newline="") as fh:
            reader = csv.DictReader(fh, strict=True)
            if reader.fieldnames != columns:
                raise ValueError("unexpected header in codes.csv")
            table = list(reader)
        if not table:
            raise ValueError("codes.csv has no rows")
        seen, jobs = set(), []
        for i, row in enumerate(table, 2):
            if None in row or None in row.values() or not row["witness"].strip():
                raise ValueError("wrong number of fields, or no witness, in line %d of codes.csv" % i)
            rel = row["file"]
            if rel not in files or rel in seen:
                raise ValueError("line %d of codes.csv names a file that is not in codes/, or names it twice: %r" % (i, rel))
            seen.add(rel)
            n, k, d = (int(row[c]) for c in "nkd")
            if rel != "codes/code_%d_%d_%d.txt" % (n, k, d):
                raise ValueError("n, k, d in line %d of codes.csv differ from the file name" % i)
            raw = files[rel].read_bytes()
            if hashlib.sha256(raw).hexdigest() != row["sha256"].strip().lower():
                raise ValueError("SHA-256 of %s differs from codes.csv" % rel)
            jobs.append((files[rel], d, row["witness"], raw))
        if seen != set(files):
            raise ValueError("in codes/ but not in codes.csv: %s" % ", ".join(sorted(set(files) - seen)))
    except (OSError, ValueError, RuntimeError, csv.Error) as why:
        print("VERDICT: BAD INPUT (%s)" % why)
        return 1
    bad = 0
    for path, d, witness, raw in jobs:
        bad += _examine(str(path), d, witness, max_gb, print, raw) != "CONFIRMED"
        print()
    print("ALL %d CONFIRMED (every row of codes.csv: file SHA-256, n, k, d and the stored witness)" % len(table)
          if not bad else "%d NOT CONFIRMED" % bad)
    return bad


FIVE = ["XZZXI", "IXZZX", "XIXZZ", "ZXIXZ"]
STEANE = ["IIIXXXX", "IXXIIXX", "XIXIXIX", "IIIZZZZ", "IZZIIZZ", "ZIZIZIZ"]
STEANE8 = [r + "I" for r in STEANE] + ["IIIIIIIZ"]            # the Steane code and one fixed qubit
SHOR = ["ZZIIIIIII", "IZZIIIIII", "IIIZZIIII", "IIIIZZIII", "IIIIIIZZI", "IIIIIIIZZ", "XXXXXXIII", "IIIXXXXXX"]
FOUR = ["ZZII", "IIZZ", "XXXX"]                               # [[4,1,2]], with checks of weight 2 = d
RING5 = ["XZIIZ", "ZXZII", "IZXZI", "IIZXZ", "ZIIZX"]
BELL = ["XX", "ZZ"]
SELFTEST = [  # name, checks, distance to test, witness (None: the program finds one), expected verdict
    ("five-qubit code [[5,1,3]]", FIVE, 3, None, "CONFIRMED"),
    ("Steane code [[7,1,3]]", STEANE, 3, None, "CONFIRMED"),
    ("Steane code, a given witness", STEANE, 3, "X0 X1 X2", "CONFIRMED"),
    ("Steane code, the same witness with one letter per qubit", STEANE, 3, "XXXIIII", "CONFIRMED"),
    ("Steane code, FALSE claim of distance 4", STEANE, 4, None, "REFUTED"),
    ("Steane code, a witness that does not commute", STEANE, 3, "X0 X1 Z2", "WITNESS REJECTED"),
    ("Steane code, a witness of the wrong weight", STEANE, 3, "X0 X1 X2 X3 X4 X5 X6", "WITNESS REJECTED"),
    ("Steane code with a fixed qubit [[8,1,3]]", STEANE8, 3, None, "CONFIRMED"),
    ("Steane code with a fixed qubit, FALSE claim of distance 4", STEANE8, 4, None, "REFUTED"),
    ("Steane code with a fixed qubit, FALSE claim of distance 1, the witness is a check", STEANE8, 1, "Z7", "WITNESS REJECTED"),
    ("Shor code [[9,1,3]] (degenerate)", SHOR, 3, None, "CONFIRMED"),
    ("Shor code, FALSE claim of distance 4", SHOR, 4, None, "REFUTED"),
    ("[[4,2,2]]", ["XXXX", "ZZZZ"], 2, None, "CONFIRMED"),
    ("[[4,1,2]] with checks of weight two, a given witness", FOUR, 2, "Z0 Z2", "CONFIRMED"),
    ("[[4,1,2]], a witness that is a product of checks", FOUR, 2, "Z0 Z1", "WITNESS REJECTED"),
    ("five-qubit ring graph state [[5,0,3]]", RING5, 3, None, "CONFIRMED"),
    ("five-qubit ring graph state, FALSE claim of 4", RING5, 4, None, "REFUTED"),
    ("checks that do not commute", ["XXI", "ZII"], 1, None, "NOT A STABILIZER CODE"),
    # Input that must be refused.  Versions 1.0 and 1.0.1 printed CONFIRMED for the first four,
    # gave a misleading verdict for distance -1 and stopped with an error on distance -2.
    ("BAD INPUT: a witness that names a qubit the code does not have", STEANE8, 1, "Z7 Z8", "BAD INPUT"),
    ("BAD INPUT: the same, on a code without fixed qubits", SHOR, 2, "Z0 Z1 Z9", "BAD INPUT"),
    ("BAD INPUT: qubit numbers beyond the code, on a Bell pair", BELL, 2, "X2 X3", "BAD INPUT"),
    ("BAD INPUT: distance 0 with the identity as witness", RING5, 0, "IIIII", "BAD INPUT"),
    ("BAD INPUT: distance -1", RING5, -1, None, "BAD INPUT"),
    ("BAD INPUT: distance -2", RING5, -2, None, "BAD INPUT"),
    ("BAD INPUT: a distance above n", RING5, 6, None, "BAD INPUT"),
    ("BAD INPUT: the identity as witness", RING5, 3, "IIIII", "BAD INPUT"),
    ("BAD INPUT: a witness that repeats a qubit", STEANE, 3, "X0 X1 X2 X0 X0", "BAD INPUT"),
    ("BAD INPUT: a witness followed by other text", STEANE, 3, "X0 X1 X2 and more", "BAD INPUT"),
    ("BAD INPUT: a witness with too few letters", STEANE, 3, "XXXIII", "BAD INPUT"),
    ("BAD INPUT: lines of unequal length", ["XXXX", "ZZZ"], 2, None, "BAD INPUT"),
    ("BAD INPUT: a letter that is not I, X, Y or Z", ["XXAX", "ZZZZ"], 2, None, "BAD INPUT"),
    ("BAD INPUT: an empty file", [], 1, None, "BAD INPUT"),
]


def main():
    ap = argparse.ArgumentParser(description="Check [[n,k,d]] of a qubit stabilizer code.")
    ap.add_argument("file", nargs="?"); ap.add_argument("--d", type=int)
    ap.add_argument("--witness"); ap.add_argument("--max-gb", type=float, default=6.0)
    ap.add_argument("--all", action="store_true"); ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    if a.selftest:
        bad = 0
        for name, rows, d, witness, expect in SELFTEST:
            with tempfile.TemporaryDirectory() as tmp:
                p = os.path.join(tmp, "selftest.txt")
                with open(p, "w") as fh: fh.write("\n".join(rows) + ("\n" if rows else ""))
                print("# " + name); got = examine(p, d, witness)
                print("  expected %s: %s\n" % (expect, "yes" if got == expect else "NO, got " + got)); bad += got != expect
        print("SELF-TEST PASSED (%d cases)" % len(SELFTEST) if not bad else "SELF-TEST FAILED (%d of %d)" % (bad, len(SELFTEST)))
        sys.exit(1 if bad else 0)
    if a.all:
        sys.exit(1 if check_all(here, a.max_gb) else 0)
    if not a.file: ap.error("give a file, --all or --selftest")
    sys.exit(0 if examine(a.file, a.d, a.witness, a.max_gb) == "CONFIRMED" else 1)


if __name__ == "__main__":
    main()
