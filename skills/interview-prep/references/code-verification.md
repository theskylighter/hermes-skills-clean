---
name: code-verification
description: Systematic procedure for verifying interview-prep content against actual project codebases
---

# Code Verification for Interview Prep

## When to use

Use when a project's actual code is available on the user's machine or GitHub and you need to verify claims in interview-deep-dive.md, resume, or Notion content before writing or updating interview prep.

## Systematic reading order

Read files in this order — each layer builds on the previous:

1. **README.md** — project overview, tech stack claims, setup instructions
2. **Development guide / docs** (if present, e.g. `development_interview_guide.md`) — treat as a tutorial, NOT truth. Flag any claim that contradicts actual code.
3. **Backend entry point** — `server.js` or `app.js` — confirms framework, middleware stack, port
4. **Prisma schema / ORM models** — the ground truth for entities, fields, relations, enums. This is what you draw in interviews.
5. **Controllers** — business logic, transaction usage, validation, error handling
6. **Routes** — endpoint count, auth middleware wiring, role restrictions
7. **Middleware** — auth logic, role checks, error handling
8. **Lib files** — utilities (pagination, prisma client, time helpers)
9. **Frontend package.json** — confirms actual frontend framework (React vs vanilla JS vs other)

## The dev guide is NOT truth

A project's `development_interview_guide.md` or similar doc is often a tutorial written at a point in time. It can be stale:
- It may claim "vanilla JS frontend" when `package.json` has React
- It may describe a pattern the code no longer follows
- Its "To-Do" list and progress indicators are aspirational

**Rule:** When the dev guide contradicts actual code, the actual code wins. Flag the discrepancy and follow the code.

## What to verify against the deep-dive

For each project section in the deep-dive:

| Claim type | What to check | Common failure mode |
|---|---|---|
| Tech stack | `package.json` deps, `server.js` requires, schema provider | Saying "React" when it's vanilla JS, or vice versa; saying "Node.js backend" when it's FastAPI |
| Entity count & names | Schema models list | Inventing entity names that don't exist (e.g. "Courses", "AcademicStructures") |
| Architecture pattern | Controllers + routes + middleware | Claiming "immutable records + override table" when code does in-place updates |
| Auth mechanism | Auth controller + middleware + cookie settings | Claiming CSRF tokens when only SameSite cookies are used |
| Performance claims | Controller query patterns | Claiming "precomputed summaries" when code does N+1 loops |
| Endpoint count | Count unique route paths across all route files | Overcounting or undercounting |
| RBAC details | Middleware `authorizeRoles` + controller ownership checks | Claiming section-level validation when only session ownership is checked |

## Specific discrepancies found (Classroom Attendance Management System)

These were real discrepancies between the deep-dive and the actual code — use as reference patterns:

1. **Schema entities** — Deep-dive listed "Courses, Sections, AcademicStructures, Timetables, AttendanceRecords, AttendanceCorrections, DefaulterReports". Actual schema has 12 models: User, Department, Section, StudentProfile, FacultyProfile, Subject, SectionSubject, Room, TimetableSlot, LectureSession, AttendanceRecord, CorrectionRequest. The deep-dive invented entity names.

2. **Correction workflow** — Deep-dive claimed "immutable attendance records with linked override entries" and described an OverrideRecord pattern. Actual code: `attendanceRecord.update({ status: 'PRESENT' })` — in-place update. `CorrectionRequest` is the audit trail, not a separate override table.

3. **Defaulter reports** — Deep-dive claimed "precomputed attendance summaries". Actual code: nested loops with `prisma.lectureSession.count()` and `prisma.attendanceRecord.count()` inside — N+1, no precomputation.

4. **Faculty RBAC** — Deep-dive claimed "RBAC middleware validates faculty is associated with the section". Actual code: `bulkMarkAttendance` checks `session.sectionSubject.facultyProfileId === facultyProfile.id` (session ownership), then derives students from `session.sectionSubject.section.studentProfiles`. No per-student section validation.

5. **Frontend framework** — Dev guide said "vanilla JS". `package.json` has React 19 + Tailwind CSS + react-router-dom.

## What to do when you find a discrepancy

1. **Flag it explicitly** — tell the user "The deep-dive says X but the code shows Y"
2. **Follow the code** — the actual implementation is what an interviewer will ask about
3. **Present before patching** — show the user the discrepancies and let them approve fixes before editing the deep-dive
4. **Don't silently fix** — the user may have reasons for the original wording

## Verification checklist

Before declaring a project section verified:

- [ ] Read `package.json` (backend + frontend) to confirm tech stack
- [ ] Read schema/ORM models to count entities and name them correctly
- [ ] Read at least one controller that implements the claimed pattern
- [ ] Read routes to count endpoints and check auth wiring
- [ ] Read auth middleware to confirm auth mechanism
- [ ] Cross-check dev guide claims against actual code — flag staleness
- [ ] For each claim in the deep-dive, find the supporting code or mark as unverified
