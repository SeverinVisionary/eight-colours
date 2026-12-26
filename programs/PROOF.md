# The Johnson graph J(10,4) has chromatic number 9

This is the long version of the proof in the paper "Eight Colours Are Not Enough: The Johnson Graph J(10,4) Has Chromatic Number 9", with every formula described down to the last byte. The numbers of its lemmas and facts are not those of the paper.

**Status.** Computer-assisted. **No person has checked the proof.** The arguments, programs and texts were produced by large language models. No gap is known.

The proof has three parts: a hand argument (sections 2 to 9), a finite list of formulas that must be unsatisfiable (section 10),
and a program that checks that these formulas and the lists in them are the right ones (`audit/`, section 11).

## 1. Definitions and statement

- The points are 0, 1, ..., 9. A **block** is a set of 4 points; there are 210. A **triple** is a set of 3 points; there are 120.
  We write 0123 for the block {0,1,2,3}.
- **J(10,4)** is the graph whose vertices are the blocks. Two blocks are adjacent when they share exactly 3 points.
- A **proper k-colouring** gives each block one of k colours so that adjacent blocks have different colours. A colour may be unused.
  The **chromatic number** χ is the smallest k for which one exists.
- A **packing** is a set of blocks no two of which are adjacent. The colour classes of a proper colouring are packings.
- A packing P **covers** a triple T if some block of P contains T. The **leave** of P is the set of triples it does not cover.
- A block B outside a packing P is **addable** to P if P ∪ {B} is a packing. P is **maximal** if no block is addable to it.
- The **star** of a triple T is the set of the 7 blocks that contain T. Any two of them share T, so they are adjacent.
- A permutation of the 10 points acts on blocks, triples, packings and colourings. It preserves adjacency and all notions above.
  An **image** of a packing is what a permutation makes of it. Aut(P) is the group of permutations that map P to itself.

**Theorem.** χ(J(10,4)) = 9.

**Nine colours are enough.** The file `colourings/J10_4_nine_colours_colex.txt` lists the colour of each block, with the blocks in
colexicographic order (compare the largest points first). `colourings/check_colouring.py` checks that it is proper. The classes have
30, 30, 30, 28, 26, 23, 22, 20 and 1 blocks. The colouring was published by Brouwer and Etzion.

What remains is to show that **no proper 8-colouring exists**.

## 2. Three facts about packings

**Lemma 1.** A packing P covers exactly 4|P| triples, so |P| ≤ 30. If |P| = 30, every triple is in exactly one block of P.

*Proof.* A block contains 4 triples. Two blocks with a common triple are adjacent, so the blocks of P cover disjoint sets of triples.
Hence 4|P| ≤ 120, with equality only if every triple is covered. ∎

A packing with 30 blocks is called an **SQS** (Steiner quadruple system on 10 points).

**Lemma 2.** In a proper 8-colouring, each triple is in the leave of exactly one colour class.

*Proof.* The 7 blocks of the star of T are pairwise adjacent, so they have 7 different colours. Exactly one of the 8 colours is
missing, and T is in the leave of a class exactly when its colour is missing from the star. ∎

**Lemma 3.** Let P be a packing and x, y two points. The number of triples {x,y,z} in the leave of P is even.

*Proof.* There are 8 triples {x,y,z}. A block {x,y,a,b} of P covers two of them, {x,y,a} and {x,y,b}. Different blocks of P cover
different triples. So the number of uncovered ones is 8 minus an even number. ∎

## 3. Choosing the colouring

Suppose a proper 8-colouring exists. There are finitely many. **Fix one, c, for which the sum of |C|² over its 8 classes C is as
large as possible.**

**Lemma 4.** If a block B of class D is addable to another class C, then |C| < |D|.

*Proof.* Move B from D to C. Both are still packings, so the colouring is still proper. The sum changes by
(|C|+1)² + (|D|−1)² − |C|² − |D|² = 2(|C| − |D|) + 2. By the choice of c this is at most 0, so |C| ≤ |D| − 1. ∎

**Corollary 5.** Every class of largest size is a maximal packing, and the largest size is at least 27.

*Proof.* A block addable to a class C is not in C, so it lies in another class D, and |C| < |D| by Lemma 4. This cannot happen when |C| is the largest size.
Eight classes of at most 26 blocks have at most 208 blocks, fewer than 210. ∎

Applying a permutation of the points or renaming the colours does not change the class sizes. So the result is again a colouring with
the largest possible sum, and Lemma 4 and Corollary 5 hold for it too.

## 4. Five facts that come from formulas

Each formula below has one variable x_B for each block B in its range; "x_B true" means that B is in the packing P. A set of blocks Q is
**excluded** by the clause "some x_B with B in Q is false". Counting conditions use extra variables (Lemma 9). The facts use two fixed packings:

```
S    0123 0149 0158 0167 0248 0256 0279 0346 0359 0378 0457 0689 1245 1269 1278
     1347 1356 1389 1468 1579 2349 2357 2368 2467 2589 3458 3679 4569 4789 5678
M27  0123 0167 0189 0259 0268 0348 0369 0456 0479 0578 1258 1279 1349 1378 1457
     1468 1569 2345 2389 2469 2478 2567 3467 3568 3579 4589 6789
```

S is an SQS and M27 is a maximal packing with 27 blocks (audit, checks 2 and 3).

**Fact A. Every SQS is an image of S.** The list `sqs_all.txt` consists of the 2520 images of S (audit, checks 1 and 2). Formula
`sqs_exhaustion` says: P is a packing with exactly 30 blocks, and none of the 2520 listed sets is contained in P. An SQS that is not listed would satisfy it, because
two different sets of 30 blocks do not contain each other. The formula is unsatisfiable.

**Fact B. Two SQS never have exactly 1 or exactly 3 blocks in common.** Formulas `sqs_int1` and `sqs_int3` say: P is a packing with exactly
30 blocks, of which exactly 1 (exactly 3) are in S. They are unsatisfiable. For two arbitrary SQS, a permutation maps one of them to S by
Fact A, and the number of common blocks does not change.

**Fact C. No maximal packing has 28 or 29 blocks.** Formulas `A_A4_b28` and `A_A4_b29` say: P is a packing with exactly 28 (29) blocks, and each
block B is in P or adjacent to a block of P. The last condition says exactly that no block is addable. They are unsatisfiable.

**Fact D. Every maximal packing with 27 blocks is an image of M27.** The list `m27_orbit.txt` consists of all 453,600 images of M27 (audit, check 3).
Formula `A_A2` says: P is a maximal packing with exactly 27 blocks, it contains the block 0124, and none of the listed sets is contained in P. It is unsatisfiable. *Symmetry used:* let P be a
maximal packing with 27 blocks that is not an image of M27. Take a block of P and a permutation π that maps it to 0124. Then π(P) is a
maximal packing with 27 blocks, contains 0124, and is not an image of M27. So it satisfies the formula, a contradiction.

**Fact E. The packings of size 26 needed in section 7.** Let P be a packing with 26 blocks, none of them in S, such that every block addable to P is in S. Then P is an image,
under a permutation in Aut(S), of one of 93 listed packings P(26,0), ..., P(26,92). Formula `E26` has variables only for the 180 blocks outside S. It says: P is a packing with exactly 26 blocks; each block B outside S is in P or adjacent to a
block of P; and none of the 111,060 sets in `rm26_members.txt` is contained in P. That list consists of all images of the 93 packings under Aut(S) (audit, check 7). The formula is unsatisfiable.

## 5. Two cases

By Corollary 5 the largest class of c is maximal and has at least 27 blocks. By Fact C and Lemma 1 it has 27 or 30. So one of these holds:

- **Case II:** every class has at most 27 blocks, and some class has 27.
- **Case I:** some class is an SQS.

## 6. Case II: no class has more than 27 blocks

At least two classes have 27 blocks, because 27 + 7·26 = 209 < 210. Call them A and B. Both have the largest size, so both are
maximal (Corollary 5) and both are images of M27 (Fact D). They have no common block, and no common triple in their leaves (Lemma 2).

*Symmetry used.* Take a permutation that maps A to M27 and apply it to the colouring. Now A = M27, and B is a **partner** of M27: an image
of M27 that has no block and no leave triple in common with M27. There are 8080 partners. The list of case II has 540 partners
C(0), ..., C(539), and for every partner D there are a j and a permutation that maps the pair {M27, C(j)} to {M27, D} (audit, check 8).
The permutation may exchange the two members. That is allowed, because A and B play the same role. Apply its inverse. So we may assume that
M27 and C(j) are two classes and that all other classes have at most 27 blocks.

By Lemma 10 below, formula `caseII_j` is then satisfiable. All 540 formulas are unsatisfiable. So case II is impossible.

## 7. Case I: some class is an SQS

*Symmetry used.* By Fact A a permutation maps this class to S. We assume that S itself is a class. The other seven classes have 180 blocks together. Let P be a largest
one of them and s = |P|. Then s ≥ 26, because 7·25 = 175 < 180. P and S have no common block.

**Lemma 6.** Every block addable to P is in S.

*Proof.* Let B be addable to P and not in S. B is not in P, so it is in one of the other six classes, C. Then |C| ≤ s = |P| by the choice of P,
but |P| < |C| by Lemma 4. ∎

P need not be maximal: blocks of S may be addable to it.

**Lemma 7.** Suppose P is not maximal and s ≥ 27. Then s ≤ 29, and P = S′ \ S for an SQS S′ with |S ∩ S′| = 30 − s.

*Proof.* A packing with 30 blocks is maximal (Lemma 1), so s ≤ 29. Add an addable block to P. The result has 28, 29 or 30 blocks. As long as it has 28 or 29 blocks it is not maximal (Fact C), and we can add
another block. We end with an SQS S′ that contains P. Let B be one of the 30 − s blocks of S′ \ P. P ∪ {B} is part of the packing S′, so B
is addable to P, and B is in S by Lemma 6. So S′ \ P ⊆ S ∩ S′. No block of P is in S, so also S ∩ S′ ⊆ S′ \ P. Hence S ∩ S′ = S′ \ P, which has 30 − s blocks,
and P = S′ \ S. ∎

**Lemma 8.** The size s is 26, 27, 28 or 30, and up to a permutation in Aut(S), P is one of the following.

| s | P | number of listed packings |
|---|---|---|
| 30 | an SQS with no block in S | 1 |
| 28 | S′ \ S for an SQS S′ with exactly 2 blocks in S | 1 |
| 27 | an image of M27 with no block in S | 23 |
| 26 | as in Fact E | 93 |

*Proof.* Each size is treated for P maximal and for P not maximal.

- **s = 30.** P is an SQS disjoint from S. There are 144 of these, and Aut(S) maps any one to any other (audit, check 4, done for the SQS S♯ of section 9, which is an image of S).
- **s = 29, P maximal.** Impossible by Fact C.
- **s = 29, P not maximal.** By Lemma 7 there is an SQS that shares exactly 1 block with S. Impossible by Fact B.
- **s = 28, P maximal.** Impossible by Fact C.
- **s = 28, P not maximal.** By Lemma 7, P = S′ \ S with |S ∩ S′| = 2. There are 720 such sets, and Aut(S) maps any one to any other (audit, check 5).
- **s = 27, P maximal.** P is an image of M27 by Fact D. There are 24,480 images of M27 with no block in S. Each is an image under Aut(S) of one of 23 listed packings (audit, check 6).
- **s = 27, P not maximal.** By Lemma 7 there is an SQS that shares exactly 3 blocks with S. Impossible by Fact B.
- **s = 26.** By Lemma 6, P satisfies the hypothesis of Fact E, whether or not it is maximal. ∎

*Symmetry used.* A permutation in Aut(S) maps the class S to itself and P to the listed packing. Apply it to the colouring. Now S and the listed packing are classes, and
all other classes have at most s blocks.

- **s = 26, 27, 28.** By Lemma 10, one of the formulas `s26_0` to `s26_92`, `s27_0` to `s27_22`, `s28_0` is satisfiable. All 117 are unsatisfiable.
- **s = 30.** Impossible by section 9.

So case I is impossible.

## 8. The colouring formulas

**What a formula says.** Let A, B be packings without a common block, and u a number or "no bound". The formula F(A, B, u) has a variable c(q,i) for each block q and each colour i = 0, ..., 7 ("q has colour i") and a variable m(T,i) for
each triple T and colour i ("colour i is missing from the star of T"), and extra variables for counting. Its clauses, by group:

| group | in words |
|---|---|
| `alo` | every block has at least one colour |
| `edge` | two adjacent blocks do not both have colour i |
| `mdef` | m(T,i) is true exactly when no block of the star of T has colour i |
| `miss` | for each triple T, exactly one colour is missing |
| `parity` | for each pair {x,y} and colour i, an even number of the 8 variables m({x,y,z},i) are true |
| `cap` | each of the colours 0 to 5 is given to at most u blocks (group absent if there is no bound) |
| `pin` | the blocks of A have colour 7 and the blocks of B have colour 6 |
| `star` | the five blocks of the star of 012 that are in neither A nor B have the colours 0, 1, 2, 3, 4, in lexicographic order |

`miss` and `parity` follow from Lemmas 2 and 3. They are included because they help the solver.

**Counting conditions.** Let x₁, ..., x_n be variables or negated variables. The extra variables r(i,j), 1 ≤ i ≤ n−1, 1 ≤ j ≤ b, are meant to say "at least j of x₁, ..., x_i are true".

- *At most b* (0 < b < n), clauses: not x₁ or r(1,1). Not r(1,j) for j ≥ 2. For 2 ≤ i ≤ n−1: not x_i or r(i,1); not r(i−1,1) or r(i,1); for 2 ≤ j ≤ b: not x_i or not r(i−1,j−1) or r(i,j), and not r(i−1,j) or r(i,j);
  and not x_i or not r(i−1,b). Finally: not x_n or not r(n−1,b).
- *Exactly b* (0 < b < n), the same clauses and: not r(1,1) or x₁. For 2 ≤ i ≤ n−1: not r(i,1) or r(i−1,1) or x_i; for 2 ≤ j ≤ b: not r(i,j) or r(i−1,j) or x_i, and not r(i,j) or r(i−1,j) or r(i−1,j−1).
  Finally: r(n−1,b) or x_n; and, if b ≥ 2, r(n−1,b) or r(n−1,b−1).
- *Exactly one*, in the group `miss`: the clause "x₁ or ... or x_n" and *at most 1*.
- *Even*: extra variables p₂, ..., p_n, with p₁ = x₁. For j ≥ 2, four clauses say that p_j is true exactly when one of p_{j−1}, x_j is true and the other false. Last clause: not p_n.

**Layout of the files.** These six conventions carry no mathematics. With them the text fixes every formula byte for byte, so the sha256 values of section 10 can be recomputed from it.

1. *Blocks, triples and pairs* are numbered from 0 in lexicographic order. In a colouring formula c(q,i) is variable 1 + 8q + i and m(T,i) is variable 1681 + 8T + i.
2. *Extra variables* follow, from 2641 on, in the order of the groups: `miss` (by triple), `parity` (by pair {x,y}, then by colour; the x_i in the order of z), `cap` (by colour 0 to 5; the x_i in the order of the blocks). `edge`, `mdef`, `pin` and `star` need none.
3. *Inside a counter* whose first extra variable is a: r(i,j) is variable a + (i−1)b + (j−1), and in *Even* p_j is variable a + j − 2.
4. *Order and form.* The literals of a clause are sorted by variable, the clauses as sequences of signed integers. The first line is `p cnf v c` with the numbers of variables and clauses; then one clause per line, literals separated by one blank, with ` 0` at the end.
5. *Packing formulas.* x_B has the position of B in its range, counted from 1. The counter over all blocks comes first, then the counter over the blocks of S, in the order of the blocks.
6. *Cubes.* `cube_i` belongs to line i (from 0) of `cubes.txt`. Its file is G, with R♯ in colour 7 and S♯ in colour 6, followed by the seven unit clauses in the order of the seven blocks in Lemma 11, not sorted in. The first line counts them.

**Lemma 9.** If the x_i have values for which the condition holds, the extra variables can be given values that satisfy all clauses.

*Proof.* Give r(i,j) the value of "at least j of x₁, ..., x_i are true". We go through the clauses. *At most b:* if x₁ is true, at least 1 of the first 1 is true.
At least 2 of the first 1 is never true. If x_i is true, at least 1 of the first i is true. If at least j of the first i−1 are true, so are at least j of the first i. If x_i is true and at least j−1 of the first i−1 are true, at least j of the first i are true.
If x_i (or x_n) is true and at least b of the variables before it were true, more than b would be true, against the condition.
*Exactly b:* if at least 1 of the first 1 is true, x₁ is true. If at least j of the first i are true and x_i is false, at least j of the first i−1 are true. If at least j of the first i are true, at least j−1 of the first i−1 are true;
so the clause with r(i−1,j−1) holds. If x_n is false, all b true variables are among the first n−1. In every case at least b−1 of the first n−1 are true. *Exactly one* is the first clause and at most 1. *Even:* give p_j the value of "an odd number of x₁, ..., x_j are true".
Then the four clauses hold, and p_n is false because the number is even. ∎

Lemma 9 is what the proof needs. It is used for the formulas of section 4 as well: a packing with the stated properties gives a model. Whether a formula says *more* than it should is the danger; Lemma 9 excludes it for the counters. (If a formula said less than it should, it would only be harder to refute.)

**Lemma 10.** Let A and B be two classes of a proper 8-colouring that cover some common triple, and let the other six classes have at most u blocks. Then there is a permutation ρ of the points for which F(ρA, ρB, u) is satisfiable.
More precisely, this holds for every ρ that maps some triple covered by both A and B to 012.

*Proof.* Apply ρ to the colouring. This is a *permutation of the points*, so we again have a proper 8-colouring, with classes ρA and ρB, and the other six classes still have at most u blocks. Give ρA the colour 7 and ρB the colour 6. This is a *renaming of colours*.
The star of 012 has exactly one block in ρA: at least one because ρA covers 012, at most one because the blocks of a star are pairwise adjacent. The same holds for ρB. The other five blocks of the star have five different colours, all among 0 to 5. Rename the colours 0 to 5 so that these blocks get 0, 1, 2, 3, 4 in
lexicographic order. This second renaming changes neither ρA nor ρB. It respects the size bound, because the bound u is the same for all six colours.

Now let c(q,i) mean that q has colour i, and m(T,i) that colour i is missing from the star of T. `alo`, `edge`, `mdef`, `pin` and `star` hold by construction, `miss` by Lemma 2, `parity` by Lemma 3 and `cap` by the size bound. By Lemma 9 the extra variables can be chosen. ∎

**The formulas in `archive/spec` are of this form.** In each of them the two pinned packings are ρA and ρB for one permutation ρ, with (A, B, u) as below, and each pinned packing has exactly one block in the star of 012 (audit, checks 5 to 8). So ρ maps a triple covered by both to 012, and Lemma 10 applies.

| formula | A (colour 7) | B (colour 6) | u |
|---|---|---|---|
| `caseII_j` | M27 | C(j) | 27 |
| `s26_j` | S | P(26,j) | 26 |
| `s27_j` | S | j-th image of M27 | 27 |
| `s28_0` | S | S′ \ S | 28 |

The hypothesis "a common triple is covered" always holds. S covers all triples. In case II each class covers 108 of the 120 triples.

## 9. Two disjoint SQS classes

The base formula G is F with no size bound and with two disjoint SQS pinned. Here S♯ has colour 6 and R♯ has colour 7 (the names of the two colours do not matter):

```
S♯  0123 0145 0167 0189 0246 0258 0279 0349 0357 0368 0478 0569 1247 1259 1268
    1348 1356 1379 1469 1578 2345 2369 2378 2489 2567 3467 3589 4568 4579 6789
R♯  0124 0135 0168 0179 0236 0259 0278 0347 0389 0458 0469 0567 1239 1258 1267
    1346 1378 1457 1489 1569 2348 2357 2456 2479 2689 3459 3568 3679 4678 5789
```

*Symmetry used.* Let a proper 8-colouring have two SQS classes. A permutation maps the first to S♯ (Fact A). The second then becomes one of the 144 SQS disjoint from S♯, and a permutation in Aut(S♯) maps it to R♯ (audit, check 4).
Both SQS cover the triple 012, so no further permutation is needed (ρ is the identity in Lemma 10). So G is satisfiable.

**Lemma 11.** Consider the seven blocks 0345, 1345, 3456, 3457, 3458, 0346, 2346. In every model of G one can choose for each of them a colour that the model gives it, such that the colours are among 0 to 5 and adjacent blocks have different colours.

*Proof.* The first five are the blocks of the star of 345 other than 2345, which is in S♯, and 3459, which is in R♯. The last two are in the star of 346, which contains the block 3467 of S♯ and the block 1346 of R♯. By `alo` each of the seven blocks has a colour in the model. By `edge` and `pin` it is
not 6 or 7, because the block is adjacent to a pinned block of each of these colours. By `edge`, adjacent blocks have no colour in common. ∎

**Lemma 12.** There are exactly 11,520 ways to give the seven blocks colours among 0 to 5 with adjacent blocks different.

*Proof.* The first five blocks are pairwise adjacent: 6·5·4·3·2 = 720 ways. 0346 is adjacent to 0345 and 3456 but to no other of the five, which leaves 4 colours. 2346 is adjacent to 3456 and 0346 but to no other, and these two have different colours, which leaves 4. So 720·4·4 = 11,520. ∎

For each of these ways, a formula `cube_i` consists of G and seven clauses that give the seven blocks these colours. The list `cubes.txt` contains all of the 11,520 ways, each once (audit, check 4). By Lemma 11 a model of G is a model of one of the 11,520 formulas. All are unsatisfiable. So no proper 8-colouring has two SQS classes, and s = 30 is impossible.

**End of the proof.** Section 5 leaves cases I and II. Both are impossible (sections 6, 7 and 9). So there is no proper 8-colouring, and with the nine-colouring of section 1, χ(J(10,4)) = 9. ∎

## 10. The formulas

There are 22,267 formulas here; the proof needs 12,184 of them. `audit/compare_formulas.py` writes every formula with `emit2.py` and compares the sha256 with `audit/formulas.tsv.gz`, which
has one line per formula: name, family, needed or not, numbers of variables and clauses, bytes, sha256 of the formula and of the proof of the first run, verdict.

For a family with several formulas the table gives a *list digest*: the sha256 of the text with one line `name sha256` per formula, in the order of the numbers in the names.

<!-- table begin -->
**Needed: 12,184 formulas**

| family | formulas | variables | clauses each | sha256 (one formula) or list digest (several) |
|---|---|---|---|---|
| `sqs_exhaustion` | 1 | 6,480 | 30,034 | `ae5371e18119bedc7936d33c7ca8dca05205d0fa61ae73891d75f1146e58fa7a` |
| `sqs_int1` | 1 | 6,509 | 27,630 | `3f466bbee3b0811ace4b7bf1914616adf93bf3530ad29eb005c0bf3a20f882e6` |
| `sqs_int3` | 1 | 6,567 | 27,857 | `13a52dfd39fd0f057c3c165aabc0d7dbc1291b8deb4b0451ca0b9645ea7f6f4d` |
| `A_A4_b28` | 1 | 6,062 | 26,058 | `382cc183953c7a736d94f301a87a1ed888f2aceea78bd02a219e15a0b2eccf6e` |
| `A_A4_b29` | 1 | 6,271 | 26,891 | `e82a51d0dd707a9b56d87ec4bbd3e0856f9f3e55c240078dfe0c50e71b71e455` |
| `A_A2` | 1 | 5,853 | 478,826 | `bb2443d9cd61a6696e9ae01a25bed3e3a2be0ffbd29b753145274727dcbd95a1` |
| `E26` | 1 | 4,834 | 131,582 | `6ec556a77b635b14f321fe5a0c3c84dfdae33025bb420b248a3cfb197174e439` |
| `caseII` | 540 | 39,858 | 109,877 | `4e9c108489b485af9665491deff12761696ce9175e6fa151cf7d0681d4c48c0c` |
| `s26` | 93 | 38,604 | 107,377 | `c5f9e57c6d31e40cb96f9fbf34a0f462b6ca89e36cb3acffe5c11e0bb6ccdb19` |
| `s27` | 23 | 39,858 | 109,880 | `9a5a58919aba230acbc640419aa1364605a52d3f7e0b0751f78ad7433b519845` |
| `s28` | 1 | 41,112 | 112,383 | `199a7f45a1698fb419ee3b41d3f07cefc01802dfeda48f70ca0fd2423fb78b08` |
| `cubes_live` | 11,520 | 6,000 | 41,082 | `cde63a47c4150500220eae31aff9535eac2d9fb769db446f6a4e769ab297e4f3` |

**Not needed: 10,083 formulas**

| family | formulas | variables | clauses each | sha256 (one formula) or list digest (several) |
|---|---|---|---|---|
| `cubes_dead` | 10,080 | 6,000 | 41,082 | `f28d4864bcfc9d0d2439bb4a9ea1907391a763aedf6bd6eb331930d6e52a393c` |
| `F30_completeness` | 1 | 6,000 | 22,304 | `7be8274553dc33005107573d4cea6eb63009290d4d447374eb8fcf4ab43c6f87` |
| `A_A2p` | 1 | 5,853 | 478,832 | `76041801ff2a7c4482c810082aa4ae6f7962043b4e80d98bbcdcc54bf8a33c64` |
| `A_A3` | 1 | 5,853 | 83,546 | `e6a2185d26d9ed3e66e0bd1155b5bb6bb8a28bd404bb46488ae72269a75391e5` |

<!-- table end -->

**Two runs.** In the first run all 22,267 formulas were refuted by cadical (commit `c60730422e758ef1cebe7aeddf2dda31c996bf04`), the proofs were completed by drat-trim (commit `2e3b2dc0ecf938addbd779d42877b6ed69d9a985`) and accepted by cake_lpr (commit `a36874a8b750b43fe4b385b8ddbf5b033e46a3fa`).

In the second run, on 25 December 2026, each of the 12,184 needed formulas was written by a third emitter, `repeat/own_emit.py`; its sha256 is the one in `formulas.tsv.gz`. The solver cadical 3.1.1 (commit `601d873c26b9061c6f35a5a39d59a18ed175010e`), built from source, wrote a new proof, and `repeat/own_lrat.cpp` read it.
**All 12,184 proofs were accepted; no formula was satisfiable.** This took 36 processor hours. `audit/full_repeat.tsv.gz` has one line per formula with the sha256 of the formula and of the new proof. The new proofs (0.59 TB) were not kept.

- For 42 formulas, among them all 8 that stand alone in their family, `cake_lpr` and `lrat-check` read the same proof files and accepted them too.
- 40 formulas drawn at random were run once more on another machine: accepted, with the same proofs byte for byte.

**What each needed family states, and where it is used.**

| family | in words, "there is ..." | used in |
|---|---|---|
| `sqs_exhaustion` | an SQS outside the list of 2520 | Fact A |
| `sqs_int1`, `sqs_int3` | an SQS that shares exactly 1 (3) blocks with S | Fact B |
| `A_A4_b28`, `A_A4_b29` | a maximal packing with 28 (29) blocks | Fact C |
| `A_A2` | a maximal packing with 27 blocks that contains 0124 and is not an image of M27 | Fact D |
| `E26` | a packing as in Fact E outside the list of 111,060 | Fact E |
| `caseII` | an 8-colouring with the classes M27 and C(j), the others of size at most 27 | section 6 |
| `s26`, `s27`, `s28` | an 8-colouring with the classes S and P, the others of size at most s | section 7 |
| `cubes_live` | an 8-colouring with the classes S♯ and R♯ and seven given colours | section 9 |

**Why "all unsatisfiable" implies the theorem.** If an 8-colouring existed, sections 3 to 9 would lead to a model of one of the 12,184 needed formulas. That is the only way in which they are used.

**Formulas that are not needed.**

- `cubes_dead`, 10,080 formulas. The archive also splits over colourings of the seven blocks in which two adjacent blocks, one from each star, have the same colour. Lemma 11 excludes these by hand.
- `F30_completeness`. It proves by formula that the 21,600 cubes in `cubes.txt` are enough. Lemmas 11 and 12 do this by hand.
- `A_A2p`, `A_A3`. Two other proofs of Fact D.

**Why some proofs are identical.** The 22,267 formulas are all different, but there are only 12,205 different proof files. In a dead cube two adjacent blocks v, w have the same colour i. The clause "not both v and w have colour i" and the two clauses that give them colour i contradict each other at once, so the shortened proof is a few bytes long and depends only on v, w and i. There are 3 such
pairs of blocks (0345–0346, 3456–0346, 3456–2346) and 6 colours, so 18 different proofs of 16 to 18 bytes serve all 10,080 dead cubes. No proof of a needed formula is shared. Identical files are therefore expected and not a copying error.

## 11. What the programs check

`audit/d_lists.py` recomputes the lists and reads the specifications. It uses no solver, and it runs through all 10! permutations. In its order:

1. An exhaustive search finds 2520 SQS, the same as `sqs_all.txt`.
2. S is an SQS, |Aut(S)| = 1440, and its images are all 2520. No SQS shares 1 or 3 blocks with S.
3. M27 is a maximal packing with 27 blocks. It has 453,600 images, the same as `m27_orbit.txt`.
4. The two packings of G are disjoint SQS. The images of R♯ under Aut(S♯) are all 144 SQS disjoint from S♯. `cubes.txt` contains exactly the 720·30 = 21,600 ways that are injective on each star.
5. The 720 sets S′ \ S with |S ∩ S′| = 2 are the images under Aut(S) of the packing in `s28_0`.
6. The 24,480 images of M27 disjoint from S are the images under Aut(S) of the packings in `s27_0` to `s27_22`.
7. The 93 packings in `s26_0` to `s26_92` satisfy the hypothesis of Fact E, and their images under Aut(S) are the 111,060 lines of `rm26_members.txt`.
8. M27 has 8080 partners, and the pairs in `caseII_0` to `caseII_539` reach all of them.

For every colouring formula it also checks the groups, the bound, the pinned blocks and that the five star blocks have the colours 0, 1, 2, 3, 4 in lexicographic order. For `sqs_int1` and `sqs_int3` it checks that they count the blocks of S itself. Checks 1 and 2 give Facts A and B without a formula, so `sqs_exhaustion`, `sqs_int1` and `sqs_int3` are a second route to them.

`repeat/own_lists.py` computes the same lists by another method. `audit/check_fairness.py` tests Lemma 9 on the clauses that are really written, and tests all clause groups together on the published nine-colouring.

## 12. What has to be trusted

1. **The hand argument**, sections 2 to 9.
2. **That the formulas say what section 8 says.** Three emitters write the same 12,184 formulas byte for byte; two of them are here (`audit/emit2.py`, `repeat/own_emit.py`). A reader has to compare one of them with sections 4 and 8.
3. **One of the programs that compute the lists**, for the statements marked "audit", together with Python and numpy.
4. **A checker.** The second run rests on `own_lrat.cpp`, about 100 lines, which is not a verified program. After that run a test was added to it that refuses overlong numbers; otherwise it is the program that ran. The first run rests on `cake_lpr`, whose correctness has a machine-checked proof. The solver and the converter need not be trusted: an error there would make the checker refuse.
5. The computers, and that sha256 has no accidental collision.
