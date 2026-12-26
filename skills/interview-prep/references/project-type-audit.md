# Auditing a project: DBMS vs OOAD vs LLD-ready

Use when a user asks whether an existing codebase counts as one course artifact or
another, or wants to reuse a built project for an OOAD/LLD deliverable.

## The core distinction

A DBMS project is graded on the **schema**: normalized tables, PK/FK, indexes,
enums, join tables, composite uniqueness. An OOAD/LLD project is graded on the
**behavioral structure**: classes, interfaces, design patterns, state machines,
extensibility under change.

The same domain can be either. What differs is where the state and the decision
logic live — in the database, or in the type hierarchy.

## Procedure

1. **Read the schema** (`schema.prisma`, `models/`, migrations). Catalog: models,
   enums, join tables, composite uniques, indexes, FK relations.
2. **Grep the source for pattern language**:
   ```
   grep -rlniE "class |factory|strategy|observer|singleton|abstract|interface" <src dirs>
   ```
   Zero hits across the backend is the decisive signal — there is no OOAD content.
3. **Count LOC and check the shape of the handlers.** Exported async functions that
   call the ORM directly, with business logic inlined, mean no service layer and no
   domain objects.
4. **Check folder structure.** Role-based splits (`admin/` `faculty/` `student/`)
   are auth/RBAC concerns, not a domain model.
5. **Look for the state machine already hiding in enums.** An enum with
   PENDING/APPROVED/REJECTED plus escalation fields IS a state machine stored as
   data instead of modeled as classes. This is the conversion seam.

## Reporting

State the verdict plainly, then show the evidence. Do not hedge — "it's a DBMS
project" is a useful, checkable claim. Name the specific proof: the grep hit count,
the LOC, the missing classes, the enum that should be a class hierarchy.

Then pivot to the actionable part: the specific classes that would convert it.
Users asking this question are usually mid-assignment, not curious for its own sake.

## Conversion template

Roughly 4–6 classes turn a working DBMS project into a valid OOAD/LLD artifact:

1. Extract the primary enum into an abstract base + one subclass per state.
   Move transition validation into the class; delete the scattered `if` blocks.
2. Do the same for the second lifecycle enum if one exists.
3. Pull a repeated inline calculation into a Strategy interface with one
   implementation per variant.
4. Add an Observer pair if anything in the domain triggers notifications.
5. Insert a Repository layer so handlers depend on interfaces, not the ORM. This
   alone makes the domain unit-testable without a database.

## Interview value

A built system with a genuine multi-stage approval workflow and escalation is a
stronger LLD answer than a rehearsed Parking Lot. The interviewer probes the real
domain ("can the student cancel after escalation?") and a builder can answer from
first principles. Recommend keeping the project and designing it properly once,
with written pattern rationale, rather than starting a new one.
