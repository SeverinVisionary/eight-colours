# Eight Colours Are Not Enough: complete proof and programs

Supplement to the paper "Eight Colours Are Not Enough: The Johnson Graph J(10,4) Has Chromatic Number 9" by Hanyu Yang.

**Result.** The Johnson graph J(10,4) has chromatic number 9. The same holds for J(11,5) and J(12,6).

The paper explains the result and the idea of the proof. This repository has the rest.

## Files

- `proof/eightcolours-proof.pdf`: the complete proof. The LaTeX source is next to it.
- `programs/`: the programs, the data and their description, `programs/README.md`.
- `SHA256SUMS`: checksums of all files. `./check_files.sh` compares them.

## Check the computer part

Run the steps in the table of `programs/README.md`. Time: a few minutes without the full run, about 9 hours on four cores with it. What each step needs is in `programs/README.md`.

## How this was made

The arguments, the programs and the text were produced by large language models (Claude, by Anthropic), directed by the author, and reviewed by such models. No person has checked the proof. It has not been peer reviewed.

## Licence

Everything in `programs/`: MIT. Everything else: CC BY 4.0. See `LICENSE`.

The three files `programs/colourings/J*.txt` are not covered by these licences. They are colourings published by A. E. Brouwer and T. Etzion (Adv. Math. Commun. 5 (2011), 417-424), copied from https://aeb.win.tue.nl/codes/partitions/, and they are the work of those authors.
