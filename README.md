# 22 qubit stabilizer codes above the lower bounds of the public table

**Author:** Steven Joseph Johnson  
**Version:** 1.0.3, 29 December 2026  
**DOI:** [10.5281/zenodo.25672022](https://doi.org/10.5281/zenodo.25672022) (all versions, archived at Zenodo;
it always leads to the newest). Version 1.0.1 alone: [10.5281/zenodo.25672023](https://doi.org/10.5281/zenodo.25672023)

## Changes in this version

**1.0.3 (29 December 2026): text only.** No code file changed, and `codes.csv`, `verify.py` and the 22
parameter sets are the same as in 1.0.2. A review of the released codes against earlier public work found no
earlier code at the same or better parameters, so no statement about the codes had to be withdrawn. The
changes add precision and credit:

- The steps from a base code to its relatives are now named exactly. They are parts (a), (b) and (c) of
  Theorem 6 of Calderbank, Rains, Shor and Sloane, and the section [How the relatives follow](#how-the-relatives-follow)
  says which step each row uses.
- The five added checks at 96 qubits are explained, with the papers on this step ("expurgation").
- Full reference for the `[[32,10,7]]` of Bierbrauer and Edel, *Quantum twisted codes* (Journal of
  Combinatorial Designs 8, 2000).
- Further construction credits in [Earlier work these codes build on](#earlier-work-these-codes-build-on):
  the original CSS papers, Chen's paper for the `[47,36,5]` code, the exact part of Galindo, Hernando and
  Matsumoto used for `[[68,46,6]]`, the graph-code correspondence for `[[39,0,12]]` and the additive cyclic
  codes of Calderbank, Rains, Shor and Sloane.
- [How they were found and checked](#how-they-were-found-and-checked) now says which AI system did what.
- The statement on priority now reads: "No claim of publication priority is made." The earlier wording,
  which allowed priority from the date of the first release, is withdrawn. Chen (1991) is listed as read
  only as an abstract.
- `CITATION.cff`: version, date and abstract. `SHA256SUMS.txt`: new digests for `README.md` and
  `CITATION.cff`.

Earlier versions are listed under [Versions](#versions).

## What this is

Each file in [`codes/`](codes) is a qubit stabilizer code `[[n,k,d]]`, written as one check
(stabilizer generator) per line with the letters `I`, `X`, `Y`, `Z`.

For every one of the 22 codes, the minimum distance `d` is **one more than the lower bound** listed
for the same `n` and `k` in the table of best-known qubit codes at
[codetables.de](https://www.codetables.de/) (Markus Grassl), as downloaded on 24 December 2026.

**Earlier publication.** In the sources that were checked, no earlier construction and no proven
lower bound was found that reaches any of these 22 parameter sets for qubit stabilizer codes
(without entanglement assistance).

- Before the first release, up to 26 December 2026, these were checked: codetables.de, arXiv,
  Zenodo, and selected public collections of code parameters on GitHub.
- After the first release, on the evening of 26 December 2026 US Pacific time (27 December UTC),
  the search was widened: selected full texts from arXiv on quantum code constructions, journal and
  conference papers, published tables, machine-readable lists of code parameters, and doctoral
  theses. Some of these could be read only as abstracts or listings.
- On 28 and 29 December 2026 all 22 were checked again. The sources were the codetables.de cell pages
  (still at the old lower bounds), the public boards of code improvements (CertBounds, QArena, the QEC
  Challenge index, VerifyHash, OpenRSI, Edel's tables), Zenodo, GitHub and arXiv. Nothing at the same
  or better parameters was found. The one near miss, `⟦68,52,6⟧` in arXiv:2612.33468 (20 December 2026),
  is a code for four-level systems (q = 4), not for qubits.

AI assistants did most of the searching and most of the reading of the sources. Coverage is
incomplete, above all for articles behind paywalls and for files that search engines do not index.
Read only as an abstract: C. L. Chen, *Construction of some binary linear codes of minimum distance
five* (1991). No general claim of optimality is made. No claim of publication priority is made.

Two things a reader should know:

1. **The base codes belong to families of constructions that earlier authors have studied.** See
   [Earlier work these codes build on](#earlier-work-these-codes-build-on). What is offered here is
   the particular matrices, and proofs of their distances that anyone can re-run.
2. **Fifteen of these number triples occur in an earlier public screening list, without codes.**
   The file [`prior_art_pin.json`](https://github.com/omar7550/stabilizer-codetables-records/blob/38d6e9a304241244423bc8a62b02c0ba02d8cec0/q2/data/codetables_q2_phase10/prior_art_pin.json)
   in the GitHub repository `omar7550/stabilizer-codetables-records`, dated 8 December 2026, lists
   617 starting parameter triples. None of our 22 is among them. The "standard" and "ultra
   conservative" lists also use the lower bounds from codetables.de. The "standard" list
   carries distance 12 from `[[38,0,12]]` to `[[39,0,12]]` by increasing the length by one.
   Appending a fixed qubit to a stabilizer state adds a check of weight one, so the resulting
   state has distance 1 under the convention used here and in the table. Fourteen other triples of
   ours occur in its "ultra conservative" list, and two of those, `[[68,46,6]]` and `[[93,57,8]]`,
   also in its "conservative" list. Both of those lists allow a step the file calls classical-style
   shortening, from `[[n,k,d]]` to `[[n-1,k-1,d]]`, which has no general guarantee for quantum
   stabilizer codes. Six of the 617 starting triples have the same distance as one of ours and
   differ from it by at most one in each of `n` and `k`: `[[30,9,7]]`, `[[49,29,6]]`,
   `[[69,46,6]]`, `[[69,47,6]]`, `[[73,39,8]]` and `[[74,39,8]]`.

**If you know an earlier source for any of these parameters, or you find an error, please open an
issue in this repository.** The entry will be corrected and the earlier source credited.

## The codes

The 22 entries rest on ten base codes, marked "base code" in the last column. The other 12 follow
from one of those by a standard step, or have parameters that do; they are listed because each fills
its own entry of the table, and the last column says which code they come from. The ten base codes
are not ten unrelated ideas: they fall into the five groups described under
[Earlier work these codes build on](#earlier-work-these-codes-build-on).

| Code | Table lower bound | Table upper bound | File | Kind |
|---|---:|---:|---|---|
| [[31,10,7]] | 6 | 8 | [code_31_10_7.txt](codes/code_31_10_7.txt) | follows from [[32,9,8]] (pure code: one qubit removed, one logical qubit gained) |
| [[32,9,8]] | 7 | 9 | [code_32_9_8.txt](codes/code_32_9_8.txt) | base code: algebraic construction |
| [[33,9,8]] | 7 | 9 | [code_33_9_8.txt](codes/code_33_9_8.txt) | follows from [[32,9,8]] (one fixed qubit added) |
| [[34,9,8]] | 7 | 10 | [code_34_9_8.txt](codes/code_34_9_8.txt) | follows from [[32,9,8]] (two fixed qubits added) |
| [[39,0,12]] | 11 | 14 | [code_39_0_12.txt](codes/code_39_0_12.txt) | base code: graph state on 39 vertices (the graph is given below) |
| [[48,29,6]] | 5 | 6 | [code_48_29_6.txt](codes/code_48_29_6.txt) | base code: algebraic construction |
| [[62,31,8]] | 7 | 10 | [code_62_31_8.txt](codes/code_62_31_8.txt) | base code: additive cyclic code |
| [[63,32,8]] | 7 | 10 | [code_63_32_8.txt](codes/code_63_32_8.txt) | base code: additive cyclic code |
| [[68,46,6]] | 5 | 7 | [code_68_46_6.txt](codes/code_68_46_6.txt) | base code: algebraic construction |
| [[72,39,8]] | 7 | 11 | [code_72_39_8.txt](codes/code_72_39_8.txt) | follows from [[72,40,8]] (one check added) |
| [[72,40,8]] | 7 | 10 | [code_72_40_8.txt](codes/code_72_40_8.txt) | base code: algebraic construction |
| [[73,40,8]] | 7 | 11 | [code_73_40_8.txt](codes/code_73_40_8.txt) | follows from [[72,40,8]] (one fixed qubit added) |
| [[80,47,8]] | 7 | 11 | [code_80_47_8.txt](codes/code_80_47_8.txt) | follows from [[80,48,8]] (one check added) |
| [[80,48,8]] | 7 | 10 | [code_80_48_8.txt](codes/code_80_48_8.txt) | base code: algebraic construction |
| [[81,47,8]] | 7 | 11 | [code_81_47_8.txt](codes/code_81_47_8.txt) | follows from [[80,48,8]] (one check and one fixed qubit added) |
| [[81,48,8]] | 7 | 11 | [code_81_48_8.txt](codes/code_81_48_8.txt) | follows from [[80,48,8]] (one fixed qubit added) |
| [[93,57,8]] | 7 | 12 | [code_93_57_8.txt](codes/code_93_57_8.txt) | separately found additive cyclic code; the parameters also follow from [[93,58,8]] (one check added) |
| [[93,58,8]] | 7 | 11 | [code_93_58_8.txt](codes/code_93_58_8.txt) | base code: additive cyclic code |
| [[96,61,8]] | 7 | 11 | [code_96_61_8.txt](codes/code_96_61_8.txt) | separately built matrix; the parameters also follow from [[96,62,8]] (one check added) |
| [[96,62,8]] | 7 | 10 | [code_96_62_8.txt](codes/code_96_62_8.txt) | base code: algebraic construction |
| [[97,61,8]] | 7 | 11 | [code_97_61_8.txt](codes/code_97_61_8.txt) | follows from [[96,61,8]] (one fixed qubit added); the parameters also follow from [[96,62,8]] (one check and one fixed qubit added) |
| [[97,62,8]] | 7 | 11 | [code_97_62_8.txt](codes/code_97_62_8.txt) | follows from [[96,62,8]] (one fixed qubit added) |

### How the relatives follow

The relatives use three standard steps. They are parts of Theorem 6 of A. R. Calderbank, E. M. Rains,
P. W. Shor and N. J. A. Sloane, *Quantum error correction via codes over GF(4)*, IEEE Transactions on
Information Theory 44 (1998), 1369–1387 ([arXiv:quant-ph/9608006](https://arxiv.org/abs/quant-ph/9608006)).
None of them needs a GF(4)-linear code.

- **Theorem 6(a), one fixed qubit added:** from `[[n,k,d]]` with `k > 0` to `[[n+1,k,d]]`. The new qubit gets
  a check of weight one, so the new code is impure.
  - `[[33,9,8]]` uses it once and `[[34,9,8]]` twice, starting from `[[32,9,8]]`.
  - `[[73,40,8]]`, `[[81,48,8]]` and `[[97,62,8]]` use it once, from `[[72,40,8]]`, `[[80,48,8]]` and
    `[[96,62,8]]`.
  - `[[81,47,8]]` and `[[97,61,8]]` use it once, from `[[80,47,8]]` and `[[96,61,8]]`.

  In each of these files, the checks that touch the new qubits act on nothing else, and the other checks span
  the parent's checks.
- **Theorem 6(b), one qubit removed from a pure code:** from a pure `[[n,k,d]]` with `n ≥ 2` to
  `[[n-1,k+1,d-1]]`. `[[31,10,7]]` comes from `[[32,9,8]]` at qubit 0. Put back an `I` at qubit 0 in
  each of its checks, and every resulting check lies in the span of the 32-qubit checks.
- **Theorem 6(c), one check added:** from `[[n,k,d]]` with `k > 1`, or `k = 1` and pure, to `[[n,k-1,d]]`.
  The theorem guarantees only that the distance does not fall.
  - The files `[[72,39,8]]` and `[[80,47,8]]` contain the checks of `[[72,40,8]]` and `[[80,48,8]]`, plus one
    more.
  - For `[[93,57,8]]` and `[[96,61,8]]` the step explains only the parameters. These two matrices were built
    separately and do not contain the checks of `[[93,58,8]]` or `[[96,62,8]]` as stored.

`[[48,29,6]]` meets the upper bound given in the table. With that bound, 6 is the best possible
distance for 48 qubits and 29 logical qubits.

For `k = 0` (the code `[[39,0,12]]`, a stabilizer state) the number `d` is the least weight of a
non-identity product of the checks, as in the table.

**The graph of `[[39,0,12]]`.** The file holds the checks of a graph state: check `i` has `X` on
vertex `i` and `Z` on each neighbour of `i`. Number the vertices 0 to 38. Write A(0), ..., A(18)
for vertices 0 to 18 (layer A) and B(0), ..., B(18) for vertices 19 to 37 (layer B), so that B(b) is
vertex 19 + b. Vertex 38 is joined to all 38 others. Inside the brackets, numbers are taken modulo 19.

- Inside layer A, A(a) is joined to A(a±1), A(a±4), A(a±7) and A(a±8).
- Inside layer B, B(b) is joined to B(b±1), B(b±3), B(b±4), B(b±6) and B(b±8).
- Between the layers, A(a) is joined to B(a), B(a+2), B(a+3), B(a+6) and B(a+8).

That is 76 + 95 + 95 + 38 = 304 edges.

[`codes.csv`](codes.csv) has the same list in a form a program can read, with the SHA-256 of every
code file, a witness for each code (a logical operator of weight exactly `d`; for `k = 0` a product
of checks of weight `d`), and the number of logical operators of weight `d` (for `k = 0`, of products
of checks of weight `d`), counted without regard to sign. These are counts of Pauli strings, not
of classes of strings that differ by a product of checks.

## How to check them yourself

You need Python 3.8 or later and NumPy. Nothing else.

```
python verify.py --selftest                 # textbook codes, false claims and bad input it must refuse
python verify.py codes/code_32_9_8.txt      # one code; n, k, d are read from the file name
python verify.py --all                      # all 22, with the witnesses stored in codes.csv
```

For each code `verify.py`

1. tests that all checks commute, and counts the independent ones to get `k`;
2. **proves** the lower bound: it shows that every Pauli string of weight 1 to `d-1` that commutes
   with all checks is itself a product of checks. The search is exact and uses no symmetry of the
   code; the method is described at the top of the program. 15 of the 22 codes are pure: no string
   of weight 1 to `d-1` commutes with all checks at all. The other 7 have one or two fixed qubits
   (a qubit with a single-qubit check, which holds no information), and those single-qubit checks
   and their products are the only such strings. The program removes fixed qubits first, which for
   `k > 0` changes neither `k` nor the distance, and says which ones it removed;
3. confirms a witness of weight exactly `d`, so the distance is `d` and not more.

Measured on the author's laptop (8 cores, 31.4 GB of memory) with this version, one code at a
time: each of the 21 codes other than `[[39,0,12]]` took at most 21 seconds and at most 0.23 GB of
memory at its peak; `[[39,0,12]]` took 277 seconds and 2.85 GB at its peak. Times depend on what
else the machine is doing: in other runs made while this version was being prepared,
`[[39,0,12]]` took between about 190 and 280 seconds, and `--all` between about 340 and 420.

**What the verdicts mean.** When one file is checked, `CONFIRMED` is the only positive verdict and
the only one with exit code 0. Once the command line, matrix and file name pass their checks,
`BAD INPUT` covers an integer distance outside 1 to `n`, an unreadable or identity witness,
a nonexistent qubit or a repeated qubit. Versions 1.0 and 1.0.1 could even print
`CONFIRMED` for a wrong distance in the two cases described under [Versions](#versions).

**What `--all` covers.** The checker requires the ten expected columns of `codes.csv` in order,
at least one data row and exactly one ten-field row with a nonblank witness for each file in
`codes/`. Each file must be named `code_n_k_d.txt` after its row. Nothing else may be in
`codes/`. The checker compares each file's SHA-256 with its row, then tests the parameters
and stored witness against the same bytes it hashed. It does not check `kind`,
`min_weight_count`, `table_lower` or `table_upper`, and it does not read `SHA256SUMS.txt`. It
cannot notice a code that is missing from the folder and from the list alike; for that, compare
with `SHA256SUMS.txt`, which lists every file of the release except itself. Where the `sha256sum`
tool is installed, run `sha256sum -c SHA256SUMS.txt` in the release folder.

## How they were found and checked

Steven Joseph Johnson is the publisher and directed the work. The ideas, constructions, programs,
computations and writing were done almost entirely by AI systems, on the author's own computers:

- OpenAI's Codex proposed the constructions, wrote the search programs and found the ten base codes.
  The record does not say which system made each of the twelve relatives' files.
- Google's Gemini wrote an independent checker from scratch. It agreed on every code. Gemini also
  prepared literature dossiers.
- Anthropic's Claude (Fable 5.2, as the commits of versions 1.0 to 1.0.2 record) rechecked every code with
  its own programs, wrote `verify.py` and this text, and prepared the release. OpenAI's Codex reviewed the
  corrected checker of version 1.0.2.
- For version 1.0.3, Anthropic's Claude (Opus 5.5) reviewed the earlier public work and OpenAI's Codex reviewed
  the construction credits. Claude (Opus 5.5) checked each change against the cited papers and the code files
  and wrote the new text.

The record does not say which model versions of OpenAI's Codex and Google's Gemini were used. Every one of the 22
parameter sets was confirmed by
exact computation with at least three different programs, one of them `verify.py` in this
repository. For some of the derived codes, one of those confirmations was made on the parent code
together with the step that leads from it. The 22 files here are byte for byte the files that came
out of the searches.

After the first release, the published files were downloaded and checked again by two further
methods. They agree on all 22 codes. That review also found the faults in `verify.py` that this
version corrects.

## Earlier work these codes build on

The constructions behind the base codes are of well-known kinds. The list names the closest earlier
work that was found. It was compiled with AI assistants, it is not a full survey, and corrections
are welcome.

- **`[[32,9,8]]`** (and `[[31,10,7]]`, `[[33,9,8]]`, `[[34,9,8]]`). In the qubit order of the
  32-qubit file, the `X` part and the `Z` part of every check are words of the Reed-Muller code
  RM(2,5), and the checks contain all of RM(1,5) in `X` and in `Z`. The code is not a CSS code.
  A. M. Steane's *Quantum Reed-Muller codes*
  ([arXiv:quant-ph/9608026](https://arxiv.org/abs/quant-ph/9608026), Table 1) lists `[[32,10,6]]`.
  For the setting of additive codes, and for the steps used here to obtain the other three
  parameter sets, see A. R. Calderbank, E. M. Rains, P. W. Shor and N. J. A. Sloane, *Quantum error
  correction via codes over GF(4)* ([arXiv:quant-ph/9608006](https://arxiv.org/abs/quant-ph/9608006),
  Theorem 2, and Theorem 6(b) for `[[31,10,7]]` and 6(a) for `[[33,9,8]]` and `[[34,9,8]]`). The closest
  earlier codes found are `[[32,8,8]]`, with one logical qubit fewer (M. F. Ezerman, M. Grassl, S. Ling,
  F. Özbudak and B. Özkaya, [arXiv:2405.15057](https://arxiv.org/abs/2405.15057), Table III), and
  `[[32,10,7]]` (J. Bierbrauer and Y. Edel, *Quantum twisted codes*, Journal of Combinatorial Designs 8
  (2000), 174–188, DOI `10.1002/(SICI)1520-6610(2000)8:3<174::AID-JCD3>3.0.CO;2-T`, the example just
  before Theorem 9; the authors' copy is at
  [yvesedel.de](https://www.yvesedel.de/Papers/QTBCH.pdf)). We found no earlier source for the
  coupling used in `[[32,9,8]]`.
- **`[[48,29,6]]` and `[[68,46,6]]`.** Both are related to Steane's enlargement of CSS codes
  (A. M. Steane, [arXiv:quant-ph/9802061](https://arxiv.org/abs/quant-ph/9802061)) and its later
  generalisations. `[[68,46,6]]` realizes the case without entanglement of the enlargement theorem
  of C. Galindo, F. Hernando and R. Matsumoto
  ([arXiv:2303.03079](https://arxiv.org/abs/2303.03079), Definition 5 and Theorem 6, over the binary
  field and with no entanglement used), with a nested pair of binary codes
  `[68,54,6]` and `[68,60,4]` for which we have not found an earlier publication. A computer search
  through the public classical codes we could identify as candidates did not produce such a pair;
  that search does not cover every possible code. `[[48,29,6]]` couples three orderings of the
  coordinates of the dual of a binary `[48,36,6]` code: the `[47,36,5]` code that codetables.de
  credits to C. L. Chen (*Construction of some binary linear codes of minimum distance five*, IEEE
  Transactions on Information Theory 37 (1991), 1429–1432;
  [table entry](https://www.codetables.de/BKLC/BKLC.php?q=2&n=47&k=36)), with a parity bit added.
  We have not found an earlier publication
  of this coupling. A related recent paper is C. Galindo, F. Hernando and R. Sastriques-Guardiola
  ([arXiv:2612.11065](https://arxiv.org/abs/2612.11065), 7 December 2026).
- **`[[72,40,8]]`, `[[80,48,8]]`, `[[96,62,8]]` and `[[96,61,8]]`.** The first three check
  matrices, and the first 30 checks of `[[96,61,8]]`, have the form of Steane's enlargement of CSS
  codes (A. M. Steane, [arXiv:quant-ph/9802061](https://arxiv.org/abs/quant-ph/9802061),
  Theorem 1). For these four choices that theorem gives a lower bound of 6 on the distance, and so
  does the refinement by G. Cohen, S. Encheva and S. Litsyn
  ([arXiv:quant-ph/9812065](https://arxiv.org/abs/quant-ph/9812065), Theorem 2). Steane's
  enlargement builds on the CSS construction of A. R. Calderbank and P. W. Shor
  ([arXiv:quant-ph/9512032](https://arxiv.org/abs/quant-ph/9512032), Theorem 1) and of A. M. Steane
  ([arXiv:quant-ph/9601029](https://arxiv.org/abs/quant-ph/9601029)). Distance 8 is proved for all
  four files by exhaustive computation, not by these theorems. For comparison, L. Lu, R. Yang, Y. Liu,
  Q. Fu and G. Guo ([arXiv:2607.12242](https://arxiv.org/abs/2607.12242)) report `[[80,41,9]]`, and
  give constructions that match the earlier `[[96,60,8]]`.

  **The five added checks at 96 qubits.** `[[96,61,8]]` has 35 checks. On their own, the first 30
  would define a `[[96,66]]` code. Version 1.0.2 gave its distance as 7, a value that was not checked
  again for this version. Checks 31 to 35 contain only `X` and are independent of the first 30 and of
  each other. Adding commuting checks is Theorem 6(c) of Calderbank, Rains, Shor and Sloane (above). The
  step itself only removes logical qubits. The distance rises because every logical operator of weight
  at most 7 of the 30-check code now either anticommutes with one of the five new checks or has become a
  product of checks. That is what "distance 8" means for the final file, and `verify.py` proves it. This
  way of raising the distance by adding checks is called expurgation. See M. J. Gullans, S. Krastanov,
  D. A. Huse, L. Jiang and S. T. Flammia ([arXiv:2010.09775](https://arxiv.org/abs/2010.09775),
  Proposition 1) and M. Girard ([arXiv:2611.08744](https://arxiv.org/abs/2611.08744), equation (1)).
- **`[[62,31,8]]`, `[[63,32,8]]`, `[[93,57,8]]` and `[[93,58,8]]`.** Additive codes that stay the
  same when all qubits are shifted by one place. Additive cyclic codes are described by Calderbank,
  Rains, Shor and Sloane (above, §5 and Theorem 14). That section assumes an odd length, so it covers
  63 and 93 but not 62. For all four files, the shift invariance was checked directly on the stored
  checks. Related searches use binary quasi-cyclic codes, with the two
  halves shifted together. C. Guan, R. Li, L. Lu and Y. Yao gave `[[63,31,8]]` in the first version
  of [arXiv:2112.07137](https://arxiv.org/abs/2112.07137v1) (Remark 2), and C. Guan, R. Li, J. Lv
  and Z. Ma give it again in [arXiv:2212.14225](https://arxiv.org/abs/2212.14225) (Table I). For a
  search with one generator see L. Lu, R. Xu, R. Yang and Q. Fu
  ([arXiv:2610.36700](https://arxiv.org/abs/2610.36700)). All four codes here are additive
  cyclic codes, and their distances were found by computation.
- **`[[39,0,12]]`.** A graph state whose graph has a symmetry of order 19, with one more vertex
  joined to all the others. D. Schlingemann and R. F. Werner describe graph codes
  ([arXiv:quant-ph/0012111](https://arxiv.org/abs/quant-ph/0012111)). D. Schlingemann gives the
  checks of a graph code explicitly, with `X` on a vertex and `Z` on its neighbours
  ([arXiv:quant-ph/0111080](https://arxiv.org/abs/quant-ph/0111080), Theorem IV.1, in the case
  with no input vertices). L. E. Danielsen and
  M. G. Parker describe how self-dual additive codes are represented by graphs, and classify them
  for small lengths ([arXiv:math/0504522](https://arxiv.org/abs/math/0504522)). At 39 qubits,
  M. Grassl and M. Harada found a largest distance of 11 among circulant graphs
  ([arXiv:1509.04846](https://arxiv.org/abs/1509.04846), Table 1), and K. Saito gives 11 for
  circulant graphs and for circulant graphs with one more vertex joined to all others
  ([doi:10.3934/amc.2019014](https://doi.org/10.3934/amc.2019014), Tables 1 and 3). P. Seneviratne
  and M. F. Ezerman studied metacirculant graphs
  ([arXiv:2105.12685](https://arxiv.org/abs/2105.12685)) and adding a vertex joined to all others
  to such graphs ([arXiv:2105.13021](https://arxiv.org/abs/2105.13021)). In the graph here the two
  layers have different degrees inside the layer, 8 and 10. The highest earlier distance found for
  39 qubits and `k = 0` is 11, the lower bound in the table.

## Files

| File | What it is |
|---|---|
| `codes/code_n_k_d.txt` | the 22 codes, one check per line |
| `codes.csv` | parameters, table bounds, SHA-256, witness and count for each code |
| `verify.py` | the checking program |
| `SHA256SUMS.txt` | SHA-256 of every file in this release except itself |
| `CITATION.cff` | how to cite |

## Licence

The code files, `codes.csv` and this text: [CC BY 4.0](LICENSE-CC-BY-4.0.txt). You may copy and reuse
them, including in tables of best-known codes, under the terms of that licence: in short, credit the
author, link to the licence, and say if you changed anything.  
`verify.py`: [MIT](LICENSE-MIT.txt).

## How to cite

Steven Joseph Johnson, *22 qubit stabilizer codes above the lower bounds of the public table*,
version 1.0.3, 29 December 2026. https://github.com/stevej52/new-qubit-stabilizer-codes (tag
`v1.0.3`). The [Zenodo DOI](https://doi.org/10.5281/zenodo.25672022) covers all archived versions.

## Versions

- **1.0.3** (29 December 2026): text only; see [Changes in this version](#changes-in-this-version). No
  code file changed, and `codes.csv` and `verify.py` are the same as in 1.0.2.
- **1.0.2** (27 December 2026): corrections to the checking program and to this text. **No code
  file changed, and the 22 parameter sets are the same.**
  - `verify.py` in versions 1.0 and 1.0.1 could print `CONFIRMED` for a false claim when it was
    given input that makes no sense: a witness naming a qubit the code does not have (for example
    `--d 1 --witness "Z32 Z33"` on the 33-qubit file), or distance 0 with the identity as witness
    on the `k = 0` state. Neither touches the 22 codes: their distances and witnesses are well
    formed, and all 22 were confirmed again with the corrected program. Such input now gets the
    verdict `BAD INPUT`, and the self-test includes these cases. The program also no longer prints
    "distance <=" after a rejected witness, and it refutes a false claim as soon as it finds one
    counter-example. `--all` now checks the list itself before the codes: the file checksums, and
    one ten-field row with a nonblank witness for each file in `codes/`. It verifies the same
    bytes it hashed (see above for what it cannot notice).
  - The statement about earlier publication is more careful, and the section on earlier work is new.
  - The graph of `[[39,0,12]]` was described too loosely ("two 19-cycles and a hub"); it is now
    given exactly. In `codes.csv` the column `kind` says "base code" where it said "new", and the
    row for `[[97,61,8]]` identifies its parent code.
  - The faults in the checking program, and the first of the wording points, came from an
    independent review of version 1.0. The notes on earlier work also draw on a literature search
    made after the release. Both were made with AI assistants.
- **1.0.1** (27 December 2026): adds a description and keywords to `CITATION.cff`, for the archive
  copy. No code file changed, and `codes.csv` and `verify.py` are the same as in 1.0. The DOI was
  added to this page after the release; the archived files are those of the tag `v1.0.1`.
- **1.0** (27 December 2026 UTC; 26 December in US Pacific time): first release. GitHub records the
  creation of the repository at 00:02:05 UTC and the publication of the first tagged release at
  00:03:02 UTC.
