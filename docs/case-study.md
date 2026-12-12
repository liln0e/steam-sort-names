# Case study: a rule system for sorting a 540-game Steam library

## Problem

Steam sorts a library alphabetically. With ~540 games
plus a wishlist, franchises fell apart: *Fallout: New Vegas* after *Fallout 4*,
remakes before originals, demos far from their game, *The Witcher* and its
sequels split by how Steam handles leading articles. Steam offers a hidden
per-game **sort name**, but choosing ~200 of them by hand, consistently, and
keeping them stable as the library grows, is a design problem rather than a
typing one.

## Approach

1. **Model the target system first.** Collected Steam's real ordering from the
   library page and derived the rules it follows: case-insensitive, character by
   character, `space < - < . < digits < letters`, leading *The*/*A* skipped on
   official titles (with exceptions). Orders decided by other symbols were
   declared *unreliable* instead of guessed.
2. **Design a code that sorts itself.** Two-digit pillars, `-k` for versions,
   `-0` for demos, `.5` for in-between games, extra dots for lower-priority groups.
   Every code was chosen so Steam's own order *is* the intended order.
3. **Write the rules as an algorithm with explicit priorities.** Seven ordered
   priorities (registry > Steam order > stability > official numbering >
   structure > release date > story chronology) resolve every conflict
   deterministically. A five-condition test decides what counts as an in-between
   game, so the same input always gives the same answer.
4. **Minimise change.** A saga is renamed only if Steam's order of the official
   titles is wrong or unreliable; otherwise games keep their names. New games
   take the next free slot instead of renumbering existing ones.
5. **Freeze decisions in a registry.** Approved names go into a fixed registry
   (~190 lines across 30+ sagas) that overrides the rules. The registry doubles as
   a regression suite: a run that disagrees with it is a bug in the rules.
6. **Run it through an LLM agent as the executor.** The rules were the project
   instructions of a Claude project. Each test run happened in a clean thread
   with only the rules, the registry and the data files, so the instructions had
   to be complete on their own.

## Iterations

Eight full "sort the library" runs, each followed by a review of the output,
its *Doubts* section and its *Rule proposal*. Examples of what the runs surfaced:

| Run | Finding | Fix |
|---|---|---|
| 1 | Steam skips leading *The*/*A* on official titles; the rules did not, which changed which sagas needed renaming (Outlast, The Forest, The Witcher) | Step 3 uses Steam's real displayed order |
| 1 | No rule for symbols inside a prefix (`STEINS;GATE`) | Symbols between words become spaces; acronym dots are dropped |
| 1 | Ambiguous count: did software from the licence list count? Did registry lines for wishlist games enter a library run? | Explicit invariant (received = renamed + unchanged + skipped) and scope rules per command |
| 4 | Same-studio pairs (a spiritual successor, a game outside a studio's named series) kept coming back as doubts | A "Does not form a saga" section in the registry, binding like the fixed names |
| 5 | An official sequel that does not share the brand name (*The Exit 8* → *Platform 8*) | Rule: an official sequel forms a saga even without the brand; a spiritual successor does not |
| 7 | A crossover could be grouped with the wrong franchise | Rule: a crossover goes with the saga of its base title |
| 7 | Renames forced on games already owned were easy to miss | "Also changes" section, listed separately and in place |
| 8 | Same 191 renames as run 7, no doubts, no rule proposals | Rules considered stable |

The stopping criterion was agreed up front: keep running clean tests until one
produces no doubts and no rule proposals.

## Result

* 191 sort names applied to the real library; every saga contiguous and in
  order, verified against Steam after applying.
* Rules that fit in a project prompt (<16,000 characters) and that another
  person, or another agent, can apply to a different library.
* This repository: the rules as a reusable agent skill, plus a dependency-free
  CLI with tests that automates the deterministic checks the agent used to do by
  hand (ordering, reliability, prefix normalisation, code syntax, contiguity,
  registry diff).

## Skills shown

Requirements analysis of an undocumented system, rule/algorithm design with
explicit conflict resolution, test-driven iteration with regression data,
prompt and agent engineering, technical writing in two languages, and Python
tooling with unit tests.
