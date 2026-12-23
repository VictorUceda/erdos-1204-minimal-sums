# Erdős Problem #1204: exact minimal sums of admissible k-sets for k ≤ 234

**Signed:** Víctor Uceda Uceda (victoruceda2@gmail.com). **AI disclosure:** the programs, the runs, the
adversarial review and this text were produced by Claude (Anthropic) working for the author; see the
last section for who did what.

**Status:** finite, computer-assisted partial result. It extends prior work (credited below) and says
nothing about the asymptotic question of the problem. Not peer reviewed.

## Definitions (following `FormalConjectures/ErdosProblems/1204.lean`)

* A finite set `S ⊂ ℕ` is **admissible** if for every prime `p` some residue class mod `p`
  contains no element of `S`. Only primes `p ≤ |S|` matter, because `k` elements cannot
  cover more than `k` classes.
* `A(k) = min { max S : |S| = k, S admissible }` (Lean `A`).
* `S(k) = minSum k = min { Σ_{a∈S} a : |S| = k, S admissible }`, `B(k) = S(k)/k` (Lean `minSum`, `B`).

In the Lean statement the elements are natural numbers, so 0 is allowed. Translation
`S ↦ S − min S` keeps admissibility and, if `min S > 0`, lowers the sum strictly. So **every**
sum-minimizer contains 0, and all searches restrict to sets containing 0 without losing any optimum.

`G(k)` is the sum of the first `k` terms of the greedy admissible sequence
0, 2, 6, 8, 12, 18, 20, 26, 30, 32, … (**OEIS A135311**). Every greedy prefix is admissible, so
`S(k) ≤ G(k)`.

## Prior work (not ours)

* erdosproblemaday.com working report for #1204 (July 2026, P. White with Claude): `A(k)` and
  `k·B(k)` for k ≤ 22; observes that a greedy prefix is optimal there (uniqueness not asserted).
* **backlands420, `github.com/backlands420/erdos-1204-min-mean` (22 Dec 2026):** exact `S(k)` for
  k ≤ 110 confirmed by two programs, values for 111 ≤ k ≤ 121 from one program, and the discovery
  that **the greedy prefix is sum-optimal exactly for k ≤ 92 and fails at k = 93**, with the witness
  (greedy 93-prefix) − {282, 530} + {366, 440} of sum 22474 < 22480. That result is theirs. Our
  computation was run independently on 22–23 Dec 2026, before we knew of that repository, and found
  the same threshold and the same witness; all our values for k ≤ 121 agree with theirs
  (`prior/backlands_table.json` is a copy of their table for k ≤ 110).
* laughingbear, `github.com/laughingbear/erdos-1204-lean`: Lean proofs of the asymptotic upper
  bounds `A(k) ≤ (1+o(1)) k log k`, `B(k) ≤ (1/2+o(1)) k log k`. No table.

## What is new here

1. **Exact `S(k)` (hence `B(k)`) for 122 ≤ k ≤ 234**, with witnesses. (Table in `results.txt`.)
   This also gives a second, independent confirmation of the single-program values 111–121 of the
   prior repository.
2. **Complete lists of minimizers for every 1 ≤ k ≤ 234.** The sum-minimizer is **unique for every
   k ≤ 234 except k = 109**, which has exactly two. (No uniqueness statement was made before.)
   For k ≤ 92 the unique minimizer is the greedy prefix.
3. `S(k) < G(k)` for **every** 93 ≤ k ≤ 234, and the gap grows: 6 at k = 93, 54 at k = 100,
   840 at k = 150, 1662 at k = 200, 3324 at k = 234. From k = 121 on the minimizer is no longer a
   small modification of the greedy prefix (it differs from it in most elements).
4. Sum versus max: a sum-minimizer attains `A(k)` only for
   k ∈ {1–5, 7–15, 25, 27, 31–41, 43–46, 50, 51, 54–58, 62, 67} among k ≤ 234 (k = 6 as the first
   exception was already noted in the tracker report). For k > 130 the comparison uses `A(k)` from
   OEIS A008407 rather than our own computation (marked `*` in `results.txt`).

Selected values (full table and every minimizer in `results.txt`):

| k | S(k) = k·B(k) | G(k) | minimizers |
|---:|---:|---:|---:|
| 92 | 21950 | 21950 | 1 (greedy prefix) |
| 93 | 22474 | 22480 | 1 |
| 109 | 31862 | 31916 | **2** |
| 121 | 39926 | 40158 | 1 |
| 122 | 40650 | 40898 | 1 |
| 150 | 63976 | 64816 | 1 |
| 200 | 119800 | 121462 | 1 |
| 201 | 121100 | 122772 | 1 |
| 234 | 167936 | 171260 | 1 |

## What is proved, and how it was checked

All statements are **proved by exhaustive computation**, assuming the programs and the compiler are
correct. There are no formal (Lean / proof-checker) certificates.

* **Upper bounds** (`S(k) ≤` table value) depend only on the explicit witness sets.
  `verify.py`, and independently `review/check_witnesses.py`, re-check every reported set from the
  definition: size, distinctness, sum, and a missed residue class for every prime up to the
  largest element.
* **Lower bounds and completeness of the minimizer lists** come from exhaustive branch and bound:
  * `bb.c` (Algorithm 1 below): all 1 ≤ k ≤ 234.
  * `setdfs.c` (Algorithm 2, no residue reduction, no shared code): 1 ≤ k ≤ 101.
  * `review/lbprove.c`, written from scratch by a separate adversarial-review run that was not
    told our verdict: enumerates every admissible k-set containing 0 with sum ≤ S(k).
    Run for **every 102 ≤ k ≤ 234**; in every case no set has smaller sum and the list of sets
    with sum exactly S(k) equals ours. (It uses the same branching principle as `bb.c`, with a
    different bound truncation, branching order and an explicit re-check of every leaf.)
  * `review/fixedorder.c`, a genuinely different method (assign `r_p` for all primes ≤ k in
    increasing order, no lazy-leaf rule), lower bound only: k = 93, 101, 110, 121, 150, 160, 175,
    211–219, 221, 234.
  * `naive.py`: plain brute force, k ≤ 12.
  * agreement with the prior repository for all k ≤ 121.
* `A(k)` for k ≤ 130 was recomputed only as a sanity check of the branching logic; it reproduces
  OEIS A008407 and is not a new result.

**Not proved:** anything for k > 234. "`S(k) < G(k)` for all k ≥ 93" and "the minimizer is unique
for all k ≠ 109" are only what the data show.

## Algorithm 1: `bb.c` (residue-vector branch and bound with lazy branching)

A **node** is a partial assignment `(P, r)`:
* `P` is a set of primes ≤ k.
* For each `p ∈ P`, `r_p ∈ {1, …, p−1}`.

Let `T = T(P,r) = { n ≥ 0 : n ≢ r_p (mod p) for all p ∈ P }`. The node *represents*
`F(P,r) = { S admissible, |S| = k, 0 ∈ S, S ⊆ T }`. Let `W` be the `k` smallest elements of `T`.
Note that `0 ∈ T` because `r_p ≠ 0`.

1. **Root.** `F(∅) = ` all admissible k-sets containing 0. All sum-minimizers lie there (see above).
2. **Bound.** For `S ∈ F(P,r)`, `Σ S ≥ Σ W`, because `S` is a k-subset of `T` and `W` consists of
   the k smallest elements of `T`. (In max mode, `max S ≥ max W`.)
3. **Leaf.** Suppose no prime `q ≤ k` with `q ∉ P` has all `q` classes occupied by `W`. Then `W`
   is admissible:
   * for `p ∈ P`, `W ⊆ T` misses `r_p`;
   * for unassigned `q ≤ k`, `W` misses a class by assumption;
   * for `p > k`, `W` misses a class by counting.

   Since `0 ∈ W`, we get `W ∈ F(P,r)`. By (2), `W` is optimal in the node. In sum mode it is the
   **unique** optimum, because the k smallest elements are the only k-subset with minimal sum.
4. **Branching.** Otherwise pick a *violated* prime `q ∉ P` (`W` covers all `q` classes) and
   create the children `r_q = c`, `c = 1..q−1`. This covers everything:
   * every `S ∈ F(P,r)` is admissible, so it misses some class `c` mod `q`;
   * `c ≠ 0` since `0 ∈ S`;
   * so `S ∈ F(P ∪ {q}, r ∪ {q↦c})`.

   Several children may contain the same `S`. Duplicates are removed when solutions are stored.

   This is the rigorous form of the dominance idea from the task description. We do **not** fix
   `r_p` to a class that misses the window `W`, since that would be unsound: such a class can
   remove elements beyond the window that later become necessary. Instead, a prime whose classes
   are not all hit by `W` is simply *not branched on yet*. If it is never violated, the leaf rule
   (3) applies.
5. **Pruning.**
   * Sum mode: a node or child is discarded if its bound (2) is greater than `best`. The value
     `best` starts at `G(k)` and becomes the smallest leaf value found. Because the test is strict
     (`>`), every set whose sum equals the final optimum survives to a leaf, so *all* minimizers
     are listed.
   * Before branching, the bound of every child of every violated prime is computed. This is a
     one-step lookahead and still only uses (2). The violated prime with the fewest surviving
     children is chosen. If some violated prime has no surviving child, the node is pruned, which
     is correct by (4).
   * Max mode: the test is `≥ best`, starting from `best = A008407(k)+1`. That starting value only
     limits the search region. The value is proved because a witness with max `A008407(k)` is
     found and nothing smaller exists.
6. **Finite universe.** The search works inside `[0, UB]`. Any set with sum (or max) ≤ `UB` lies
   there, because elements are distinct and nonnegative, so max ≤ sum. If `T ∩ [0,UB]` has fewer
   than `k` elements, the node contains no set within the bound.

Everything uses exact integer arithmetic. The depth is at most π(k). The code uses
residue tables of size 256, so it is valid for k ≤ 256 only.

## Algorithm 2: `setdfs.c` (independent check, no residue reduction)

This is a depth-first enumeration of sets `0 = a_1 < a_2 < … < a_k`, built one element at a time.
It uses two pruning rules:
* Partial sets must stay admissible. Subsets of admissible sets are admissible, so an inadmissible
  partial set has no admissible extension.
* `Σ_{i≤j} a_i + (k−j)·a_{j+1} + S(k−j) ≤ best`. This is valid because
  `{a_{j+1},…,a_k} − a_{j+1}` is an admissible (k−j)-set containing 0.

The values `S(m)` for `m < k` come from this same program, run in increasing `k`. The program
shares no code with `bb.c`. It ran k = 1..101 within a 15-minute limit.

## Literature / OEIS check (23 Dec 2026)

* GitHub: the two repositories credited above are the only ones on this problem that we found.
* erdosproblemaday.com `/problem/1204` and `/report/1204`: values only for k ≤ 22.
* OEIS: searching the terms of `S(k)` (0, 2, 8, 16, 28, 46, 66, 92, 122, …; also 22474, 23004,
  23540) returns no results. A135311 says nothing about sums; it notes that the greedy sequence
  does not give the minimal diameter A008407 (18 ≠ 16 at k = 6).
* Zenodo preprints by Yi Yu (Dec 2026) on `A` versus `2B` asymptotics contain no table.
* We found no source with `S(k)` beyond k = 121 and none with uniqueness statements. This is a
  search result, not a proof that none exists.

## Files and how to reproduce

| file | purpose |
|---|---|
| `bb.c` | main exact solver: `./bb k sum UB` or `./bb k max UB` |
| `run_one.sh` | runs one k: sum mode with UB = G(k), then max mode with UB = A008407(k)+1 |
| `greedy.py` | greedy sequence (A135311) with prefix sums, written to `greedy.txt` |
| `setdfs.c` | independent exact solver (`./setdfs KMAX`), output in `setdfs_out.txt` |
| `naive.py` | naive brute force for k ≤ 12, output in `naive_out.txt` |
| `verify.py` | checks every reported set from scratch |
| `crosscheck.py` | compares `bb` with `setdfs` and `naive` |
| `make_results.py` | builds `results.txt` |
| `data/raw/` | raw `bb` output per k |
| `data/b008407.txt`, `data/b135311.txt` | OEIS b-files |

```
cc -O2 -o bb bb.c && cc -O2 -o setdfs setdfs.c
python3 greedy.py 400 > greedy.txt
seq 1 130 | xargs -P 3 -n 1 ./run_one.sh            # sum + max, about 2 min on 3 cores
seq 131 234 | MAXMODE=0 xargs -P 3 -n 1 ./run_one.sh  # sum only; k=234 alone takes about 76 CPU-min
./setdfs 101 > setdfs_out.txt; python3 naive.py 12 > naive_out.txt
python3 verify.py; python3 crosscheck.py; python3 make_results.py
```

Running times (CPU seconds, with 3 jobs in parallel): k ≤ 100 under 0.2 s each; k = 150 10 s;
k = 200 8.4 min; k = 234 76 min. The search tree grows about 2.3× every 10 steps of k lower down
and about 1.8× near k = 234.

Reviewer programs (in `review/`): `cc -O2 -o lbprove lbprove.c && ./lbprove k S(k)` and
`cc -O2 -o fixedorder fixedorder.c && ./fixedorder k S(k)`; outputs in `review/out/`,
`python3 review/summarize.py` prints the coverage.

## Who did what

* Claude (Anthropic), working for the author: design and code of `bb.c`, `setdfs.c`, the scripts,
  the runs (22–23 Dec 2026, one Apple-silicon laptop), and this text.
* A separate Claude run acted as adversarial referee without being given a verdict: it audited
  `bb.c`, wrote `lbprove.c`, `fixedorder.c` and `check_witnesses.py` from scratch, re-proved every
  value for 102 ≤ k ≤ 234, and searched for prior work. Its objections (credit to the prior
  repository, the missing k = 201, the wrong stated code limit, uniqueness coverage) are all
  resolved in this version.
* The author has not verified the mathematics by hand.
