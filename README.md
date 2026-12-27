# 22 qubit stabilizer codes above the lower bounds of the public table

**Author:** Steven Joseph Johnson  
**Version:** 1.0.1, 27 December 2026  
**DOI:** [10.5281/zenodo.25672023](https://doi.org/10.5281/zenodo.25672023) (this version, archived at Zenodo);
all versions: [10.5281/zenodo.25672022](https://doi.org/10.5281/zenodo.25672022)

## What this is

Each file in [`codes/`](codes) is a qubit stabilizer code `[[n,k,d]]`, written as one check
(stabilizer generator) per line with the letters `I`, `X`, `Y`, `Z`.

For every one of the 22 codes, the minimum distance `d` is **one more than the lower bound** listed
for the same `n` and `k` in the table of best-known qubit codes at
[codetables.de](https://www.codetables.de/) (Markus Grassl), as downloaded on 24 December 2026.

To the author's knowledge none of these parameters has been published before. Before release the
following were searched, up to 26 December 2026: codetables.de, arXiv, Zenodo, and the public
collections of new code parameters posted on GitHub during 2026. Journal articles behind paywalls
were **not** searched. No claim is made that these codes are optimal, and no claim of priority is
made beyond the date of this release.

**If you know an earlier source for any of these parameters, or you find an error, please open an
issue in this repository.** The entry will be corrected and the earlier source credited.

## The codes

10 of the 22 are separate constructions. The other 12 follow from one of those by a standard step,
or have parameters that do; they are listed because each fills its own entry of the table, and the
last column says which code they come from.

| Code | Table lower bound | Table upper bound | File | Kind |
|---|---:|---:|---|---|
| [[31,10,7]] | 6 | 8 | [code_31_10_7.txt](codes/code_31_10_7.txt) | follows from [[32,9,8]] (pure code: one qubit removed, one logical qubit gained) |
| [[32,9,8]] | 7 | 9 | [code_32_9_8.txt](codes/code_32_9_8.txt) | new: algebraic construction |
| [[33,9,8]] | 7 | 9 | [code_33_9_8.txt](codes/code_33_9_8.txt) | follows from [[32,9,8]] (one fixed qubit added) |
| [[34,9,8]] | 7 | 10 | [code_34_9_8.txt](codes/code_34_9_8.txt) | follows from [[32,9,8]] (two fixed qubits added) |
| [[39,0,12]] | 11 | 14 | [code_39_0_12.txt](codes/code_39_0_12.txt) | new: graph state (two 19-cycles and a hub) |
| [[48,29,6]] | 5 | 6 | [code_48_29_6.txt](codes/code_48_29_6.txt) | new: algebraic construction |
| [[62,31,8]] | 7 | 10 | [code_62_31_8.txt](codes/code_62_31_8.txt) | new: additive cyclic code |
| [[63,32,8]] | 7 | 10 | [code_63_32_8.txt](codes/code_63_32_8.txt) | new: additive cyclic code |
| [[68,46,6]] | 5 | 7 | [code_68_46_6.txt](codes/code_68_46_6.txt) | new: algebraic construction |
| [[72,39,8]] | 7 | 11 | [code_72_39_8.txt](codes/code_72_39_8.txt) | follows from [[72,40,8]] (one check added) |
| [[72,40,8]] | 7 | 10 | [code_72_40_8.txt](codes/code_72_40_8.txt) | new: algebraic construction |
| [[73,40,8]] | 7 | 11 | [code_73_40_8.txt](codes/code_73_40_8.txt) | follows from [[72,40,8]] (one fixed qubit added) |
| [[80,47,8]] | 7 | 11 | [code_80_47_8.txt](codes/code_80_47_8.txt) | follows from [[80,48,8]] (one check added) |
| [[80,48,8]] | 7 | 10 | [code_80_48_8.txt](codes/code_80_48_8.txt) | new: algebraic construction |
| [[81,47,8]] | 7 | 11 | [code_81_47_8.txt](codes/code_81_47_8.txt) | follows from [[80,48,8]] (one check and one fixed qubit added) |
| [[81,48,8]] | 7 | 11 | [code_81_48_8.txt](codes/code_81_48_8.txt) | follows from [[80,48,8]] (one fixed qubit added) |
| [[93,57,8]] | 7 | 12 | [code_93_57_8.txt](codes/code_93_57_8.txt) | separately found additive cyclic code; the parameters also follow from [[93,58,8]] (one check added) |
| [[93,58,8]] | 7 | 11 | [code_93_58_8.txt](codes/code_93_58_8.txt) | new: additive cyclic code |
| [[96,61,8]] | 7 | 11 | [code_96_61_8.txt](codes/code_96_61_8.txt) | separately built matrix; the parameters also follow from [[96,62,8]] (one check added) |
| [[96,62,8]] | 7 | 10 | [code_96_62_8.txt](codes/code_96_62_8.txt) | new: algebraic construction |
| [[97,61,8]] | 7 | 11 | [code_97_61_8.txt](codes/code_97_61_8.txt) | separately built matrix; the parameters also follow from [[96,62,8]] (one check and one fixed qubit added) |
| [[97,62,8]] | 7 | 11 | [code_97_62_8.txt](codes/code_97_62_8.txt) | follows from [[96,62,8]] (one fixed qubit added) |

`[[48,29,6]]` meets the upper bound given in the table, which would settle that entry at 6.

For `k = 0` (the code `[[39,0,12]]`, a stabilizer state) the number `d` is the least weight of a
non-identity product of the checks, as in the table.

[`codes.csv`](codes.csv) has the same list in a form a program can read, with the SHA-256 of every
code file, a witness for each code (a logical operator of weight exactly `d`; for `k = 0` a product
of checks of weight `d`), and the number of logical operators of weight `d` (for `k = 0`, of products
of checks of weight `d`), counted without regard to sign.

## How to check them yourself

You need Python 3.8 or later and NumPy. Nothing else.

```
python verify.py --selftest                 # textbook codes, and false claims it must reject
python verify.py codes/code_32_9_8.txt      # one code; n, k, d are read from the file name
python verify.py --all                      # all 22, with the witnesses stored in codes.csv
```

For each code `verify.py`

1. tests that all checks commute, and counts the independent ones to get `k`;
2. **proves** the lower bound: it shows that no Pauli string of weight 1 to `d-1` commutes with all
   checks. The search is exact and uses no symmetry of the code; the method is described at the top
   of the program. 15 of the 22 codes are pure: no such string exists at all. The other 7 have one or two
   fixed qubits (a qubit with a single-qubit check, which holds no information); the program removes
   fixed qubits first, which changes neither `k` nor the distance, and says which ones it removed;
3. confirms a witness of weight exactly `d`, so the distance is `d` and not more.

Measured on a laptop (8 cores, 32 GB), one code at a time: every code except `[[39,0,12]]` takes
at most 14 seconds and well under 1 GB of memory; `[[39,0,12]]` takes about 3 minutes and
about 4 GB; all 22 together take about 5 minutes.

## How they were found and checked

The codes were found by computer searches run on the author's own computers with AI coding
assistants, under the author's direction. Every code was then checked by at least three exact
programs written separately from one another: the program that found it, `verify.py` in this
repository, and at least one further program. The files here are byte for byte the files those
programs checked.

## Files

| File | What it is |
|---|---|
| `codes/code_n_k_d.txt` | the 22 codes, one check per line |
| `codes.csv` | parameters, table bounds, SHA-256, witness and count for each code |
| `verify.py` | the checking program |
| `SHA256SUMS.txt` | SHA-256 of every file in this release |
| `CITATION.cff` | how to cite |

## Licence

The code files, `codes.csv` and this text: [CC BY 4.0](LICENSE-CC-BY-4.0.txt). You may copy and reuse
them, including in tables of best-known codes, with credit to the author.  
`verify.py`: [MIT](LICENSE-MIT.txt).

## How to cite

Steven Joseph Johnson, *22 qubit stabilizer codes above the lower bounds of the public table*,
version 1.0.1, 27 December 2026. Zenodo. https://doi.org/10.5281/zenodo.25672023

Source repository: https://github.com/stevej52/new-qubit-stabilizer-codes

## Versions

- **1.0.1** (27 December 2026): adds a description and keywords to `CITATION.cff`, for the archive
  copy. No code file changed, and `codes.csv` and `verify.py` are the same as in 1.0. The DOI was
  added to this page after the release; the archived files are those of the tag `v1.0.1`.
- **1.0** (27 December 2026, 00:02 UTC; 26 December in US Pacific time): first release.
