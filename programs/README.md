# Eight Colours Are Not Enough: programs and lists

In this folder "the paper" means the complete proof, `../proof/eightcolours-proof.pdf`. Numbers of lemmas and propositions are those of that text.

For the paper "Eight Colours Are Not Enough: The Johnson Graph J(10,4) Has Chromatic Number 9" by Hanyu Yang.

**Theorem.** The 4-element subsets of a 10-element set cannot be coloured with eight colours such that subsets sharing three elements get different colours. Nine colours are enough, so the chromatic number of J(10,4) is 9. The same holds for J(11,5) and J(12,6).

The proof reduces the statement to 12,184 formulas that must be unsatisfiable.

The first steps need Python 3 with numpy. The steps with `second_run.sh` need Linux, git, make, a C++ compiler, Python 3.11 or newer, and the network once: `setup` fetches the solver CaDiCaL from GitHub.

| step | command | time on 4 cores |
|---|---|---|
| the lists, orbits and pinned packings are the right ones | `python3 audit/d_lists.py` (needs numpy) | 1 min |
| the same by another method | `python3 repeat/own_lists.py` | 1 min |
| every formula has the checksum in the table | `python3 audit/compare_formulas.py` | 1 min |
| the clauses do not say more than they should | `python3 audit/check_fairness.py` | 3 s |
| the nine-colourings are proper | in `colourings/`: `python3 check_colouring.py 10 4 J10_4_nine_colours_colex.txt`, `11 5 J11_5_nine_colours_colex.txt`, `12 6 J12_6_nine_colours_lex.txt` | 1 s |
| build solver and checker, test them on known answers (Linux only, as are the next two) | `./second_run.sh setup` | some minutes |
| refute seven formulas of five kinds | `./second_run.sh some` | some minutes |
| refute all 12,184 | `./second_run.sh part K` for K = main, 0, ..., 7, again until complete | 9 hours |

- `PROOF.md`: long version of the proof, with the exact format of the formulas.
- `archive/spec`, `archive/lists`: one specification per formula (the cubes share one) and the lists they use.
- `audit/formulas.tsv.gz`: one line per formula. `audit/full_repeat.tsv.gz`: the record of the second run, one line per needed formula with the checksum of its proof.
- `colourings/`: colourings published by A. E. Brouwer and T. Etzion (Adv. Math. Commun. 5 (2011) 417-424), from https://aeb.win.tue.nl/codes/partitions/.

`archive/spec` also has files that the proof does not need; section 10 of `PROOF.md` lists the formulas, and `F30_base` and the two controls are further ones.

The proofs of the formulas are not here: they have 0.6 terabytes. The second run writes them again.

**How this was made.** The arguments, programs and texts were produced by large language models (Claude, by Anthropic), directed by the author. No person has checked the proof.

Licence of the programs and texts: MIT. The colourings are the work of the authors named above.
