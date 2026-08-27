# Curriculum and Progression

## Instructional unit

Python Power Lab contains **96 academy missions**: 24 in each of four laboratories. Every lab
teaches eight principal concepts using the same three-mission learning arc:

1. **Introduce** — one new concept, demonstrated with strong guidance.
2. **Guided practice** — the same concept in a slightly different context.
3. **Independent challenge** — no new concept; demonstrate the concept with less help.

Two arcs form a six-mission chapter. Four chapters form a laboratory. No mission is intended to
introduce more than one new concept. Previously learned tools may be reused, but the mission UI
labels them as practice rather than presenting them as another new power.

## Concept allocation

| Laboratory | Eight concept arcs |
|---|---|
| Block Builder | Coordinates; function calls; variables; `for` loops; `range`; nested loops; `if/else`; defining functions |
| Robot Range | Sequences; debugging; orientation state; applying `for`; Boolean questions; sensor conditions; `while`; defining functions |
| Galactic Institute | Numeric variables; controlled experiments; velocity; vectors; update loops; measurement; objects; collections |
| Creature Research | Attributes; hypotheses; randomness; probability; averages; filtering; models; controlled variables |

The course therefore introduces 32 principal concepts. Each appears in three consecutive missions
and is reused later, producing at least 96 deliberate concept encounters before sandbox practice.

## Cross-lab gates

| Content opened | Requirement |
|---|---|
| Robot Chapter 1 | 6 Block stars |
| Robot Chapters 2–4 | 12, 21, then 24 Block stars |
| Galaxy Chapter 1 | 12 Block + 6 Robot stars |
| Galaxy Chapters 2–4 | 12, 18, then 24 Robot stars |
| Creature Chapter 1 | 24 Block + 18 Robot + 21 Galaxy stars |
| Creature Chapter 2 | 24 Galaxy stars |
| Creature Chapters 3–4 | 21, then 24 Robot stars |

Within each lab, Mission N also requires Mission N−1. These chapter gates prevent a learner from
unlocking a favorite lab once and abandoning its prerequisites. Sandboxes open with their lab;
the Concept Playground always remains available for review.

## Authored versus procedural Robot levels

All 24 core Robot missions are authored so maze shape, vocabulary, available blocks, and the
intended solution match the teaching arc. A breadth-first solver validates every maze.

A future optional **Robot Challenge Radio** can generate bonus mazes, reject unreachable or trivial
layouts with the solver, and estimate difficulty from path length and branching. Generated levels
should award optional badges, never gate the authored curriculum.

## Why there is no 3D cube yet

A 3D twist puzzle can teach nested lists, coordinate transforms, permutations, and state search.
Those are worthwhile advanced topics, but the spatial interface can hide the Python lesson. It is
reserved for a later Transformation Lab after collections, functions, and state are mastered.
