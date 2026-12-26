---
name: lld-interview-prep
about: Build an LLD (low-level design) interview prep guide — the design-pattern curriculum, the problem tiers, and the delivery practice.
---

# LLD Interview Prep Guide Construction

Use when asked to build, extend, or audit an LLD / design-patterns / system-design-at-class-level
study guide. Distinct from HLD (component/deployment) and from a generic OOP course syllabus.

## The core mechanic

An LLD round is 45–60 min: clarify requirements, draw 5–8 classes, then defend the design when
the interviewer adds a feature. The skill being tested is **identifying the one dimension of the
problem that varies, then choosing the pattern that makes that dimension pluggable.** Say this up
front in the guide — candidates who only memorise pattern→problem associations perform worse in the
live round than candidates who reason about the varying dimension.

## Auditing the reading order (the thing that is usually wrong)

A naive guide jumps straight to patterns, which produces cargo-cult answers: the reader memorises
the Parking Lot classes and cannot say why `ParkingFloor` owns the spots. The order that produces
reasoning instead:

1. **OOP foundations** — the four pillars, plus class relationships. Association vs aggregation
   vs composition is the most-skipped and most-graded topic in the whole subject.
2. **SOLID + DRY/KISS/YAGNI** — pictures before code.
3. **All patterns, ordered by LLD frequency, not alphabetically.** Creational → structural →
   behavioral, with Strategy/Observer/State hoisted to the top of behavioral: those three account
   for roughly half of all LLD questions.
4. **UML**, including a class-diagram reference folder. A pattern guide that never shows the
   diagram it will be asked to draw is incomplete.
5. **Problems, ordered so each teaches a pattern the next builds on.** Cluster State problems
   (Parking Lot → Vending Machine → Elevator → Tic Tac Toe), then Observer problems
   (LinkedIn → Pub Sub), then Splitwise. Deliberate scaffolding beats a difficulty sort.
6. **Verbal defense.**
7. **Mocks.**

## The 12 patterns that matter

Strategy · Factory / Abstract Factory · Observer · State · Decorator · Singleton · Adapter ·
Builder · Command · Iterator · Proxy · Facade

Everything else (Flyweight, Bridge, Visitor, Mediator) appears rarely. Teach the 12 properly,
skim the rest for recognition, and **say which is which** in the guide so the reader can skip.

## Every pattern needs its cost, not just its definition

Strategy adds indirection. Singleton kills testability. Observer creates hidden coupling. A reader
who can state only what a pattern does cannot use it under interrogation. For each pattern give:
what problem it solves, what it costs, and what breaks if the wrong one is used. The interviewer
finds the gap in about five minutes if the tradeoff is missing.

## Problem practice protocol

**Write before you look.** Requirements → classes → relationships → pattern justification, on paper.
Then compare against the reference. The gap between the reader's answer and the reference is the
actual learning signal — reading the solution first destroys it.

## Verbal defense is the deciding skill

The part everyone skips. Rehearse the extension questions out loud:

- "Now add a new payment type" → the design should absorb it in one new class
- "Now notify by SMS too" → Observer
- "This is getting slow, how do we scale" → this is where the answer stops, not where it continues

Record one rehearsal. It is the highest-leverage hour in the prep, and it is uncomfortable, which
is why it gets skipped.

## Making the guide a one-stop place

The user asking for "one place I visit" is asking for three things beyond content:

- **Inline links at the point of use**, not a link dump at the bottom.
- **A verified link hub**, split into backbone resources and adjacent ones (HLD, concurrency) with
  an explicit "only after LLD is solid" warning — otherwise they rabbit-hole into system design
  and never finish.
- **Ordering rebuilt, not appended.** The user will notice and say so if the sequence is unchanged.

Verify numbers before printing them. Sub counts, view counts, and subscriber figures drift; a
confident wrong figure in a study guide is worse than an omitted one, and the user checks.

## Positioning OOAD vs LLD vs DBMS

- **DBMS project** → normalized schema, keys, indexes, constraints. The artifact is the schema.
- **OOAD project** → UML, requirements, use cases, pattern justification. The artifact is the design
  document; code is a demo that the classes are real, not a product.
- **LLD interview** → class-level design under time pressure, defended verbally. No architectural
  diagrams, almost never code.

OOAD coursework and LLD prep reinforce each other; the real gap between them is delivery speed, not
knowledge. Say this when a user worries their course project is wasted effort.

## Using the user's own project as the LLD example

A real domain beats a rehearsed Parking Lot. A two-stage approval workflow with escalation is a
genuine state machine, and the reader can walk an interviewer through states that exist because
they built them.

To make the claim honest, check the code for what the project **lacks** as well — patterns
commonly missing from a working CRUD app (Observer for notification fan-out, a proper State
hierarchy, Factory for the type-dispatch). "Here's the 5 classes that convert it" is more useful
than praise, and it is checkable.
