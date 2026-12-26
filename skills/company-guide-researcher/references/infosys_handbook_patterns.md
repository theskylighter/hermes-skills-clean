---
title: Infosys Handbook Design Patterns Reference
source: 7 Infosys SP L1/DSE 2026 handbook PDFs (provided by user, deep-read September 2026)
date: 2026-09-15
---

# Infosys Handbook Design Patterns Reference
*(Deep-Read Analysis — Do Not Guess Format)*

## Source Documents Analyzed (9 PDFs total)

| PDF | Pages | Content Type | Key Format Discovery |
|-----|-------|-------------|---------------------|
| CoreCS-Handbook-Part1-1-25.pdf | 25 | Core CS: OOP, DBMS, OS (Part 1) | **9-part topic format** (not 8) with sub-numbered sections like "4 Layer-by-Layer Cheat Table" |
| CoreCS-Handbook-Part2-1-12.pdf | 12 | Core CS: Networks, Cross-subject scenarios (Part 2) | **Same 9-part format** for CN topics; OSI model has "4 Layer-by-Layer Cheat Table" + "5 Dry Run" sub-sections |
| DSA Handbook Sample.pdf | 32 | DSA Handbook (sample) | **12-part DSA format** (not 9) — adds Dry Run, Complexity, Interview Explanation Script, Follow-up Optimization, Similar Problems |
| DSA Handbook Ch8 (Linked List).pdf | 8 | DSA Chapter 8: Linked List | Confirmed 12-part format; Dry Run tables with column headers |
| SQL Interview Handbook (1)-99-116.pdf | 18 | SQL: Scenario-based questions | **5-part scenario format**: Problem Context → WHY → Sample Schema+Data → Q&A Solutions → Follow-up |
| Interview Bible HR+MR+B Behavioural.pdf | 28 | HR/MR/Behavioural Bible | **6-part HR format** + Chapter-level scoring framework (Green/Red flags, Confidence checklist) |
| System Design Vol 1 (Foundations).pdf | 31 | System Design & LLD Volume 1 | **7-part sub-numbered format**: 2.1 Problem Statement → 2.2 Professional Diagram → 2.3 Java Implementation → 2.4 Dry Run → 2.5 Advantages → 2.6 Limitations → Interview-Ready Answer + Follow-ups |
| System Design Vol 2 (LLD).pdf | 10 | System Design Volume 2: Scenarios + 100 Qs | **LLD case format**: 13.1.1 Requirements → 13.1.2 UML Class Diagram → 13.1.3 Java Skeleton → 13.1.4 Relationships → 13.1.5 Interview Discussion |
| Java Interview Bible Part1.pdf | 13 | Java OOP deep-dive | **8-part Java-specific format**: 01 Concept → 02 Internal Working → 03 Professional Visual Diagram → 04 Java Implementation → 05 Step-by-Step Execution → 06 Common Interview Traps → 07 Interview Ready Answer → 08 Follow-up Questions |

## Corrected Formats (Verified from actual PDF text extraction)

### Core CS Topic Format (9-part)
*From CoreCS-Handbook-Part1, pages 6-9 (Encapsulation topic)*

1. **Why Infosys asks this** — interviewer intent
2. **INTUITION** — conceptual explanation
3. **REAL-WORLD ANALOGY** — concrete analogy
4. **COMMON INTERVIEW TRAP** — weak answer + why it fails
5. **2 Detailed Explanation** — code-backed explanation
6. **3 Professional Diagram** — ASCII/UML diagram
7. **4 Dry Run** — numbered steps + CONSOLE OUTPUT (e.g., "Step 1 — ...")
8. **5 Advantages & Limitations** — ADvantages / LIMITATIONS split (bulleted lists)
9. **INTERVIEW-READY ANSWER (60-90 SEC)** — spoken answer
10. **8 Follow-up Questions & Answers** — Q. / A. pairs
11. **Chapter Summary** (at chapter end) — Pillar | One-line essence table

**Important sub-section variants:**
- Some CS topics have "4 Layer-by-Layer Cheat Table" as part 6 (e.g., OSI model)
- Some have "5 Dry Run — <scenario>" as part 7 with multi-step numbered trace
- The numbered parts go 1-5 (2, 3, 4, 5), NOT 1-8 as previously recorded
- The "2" prefix on "Detailed Explanation" and "3" prefix on "Professional Diagram" are stylistic labels, not part of the sequential numbering

### DSA Problem Format (12-part)
*From DSA Handbook Sample, pages 5-8 (Maximum Subarray problem)*

1. **Difficulty / Pattern / Asked because** — metadata header
2. **1. Interview Intuition** — approach without implementation
3. **2. Brute Force Thinking** — naive approach + why rejected
4. **3. Optimal Logic** — bullet-point algorithmic logic
5. **4. Pseudocode** — numbered pseudocode
6. **5. Step-by-Step Algorithm** — numbered procedure
7. **6. Visual Explanation** — pointer-by-pointer diagrams
8. **7. Code** — full Java implementation with line numbers
9. **8. Dry Run** — table-based trace with column headers
10. **9. Complexity** — time + space analysis with justification
11. **10. Interview Explanation Script** — 60-90 sec spoken answer
12. **11. Follow-up Optimization** — Q/A pairs
13. **12. Similar Problems** — bullet list of related problems

### HR/Behavioral Question Format (6-part)
*From HR Bible, pages 12-15 (Tell Me About Yourself)*

1. **Why the interviewer asks this** — trait being scored
2. **What not to say** — weak answer + why it fails
3. **Ideal answer structure** — skeleton (e.g., PRESENT → FOUNDATION → DIRECTION → HANDOFF)
4. **Interview-ready answer** — 60-90 sec, multiple tiers (Average Freshman / Strong Freshman / Internship Candidate / AI/Backend Candidate)
5. **Likely follow-ups** — 3-5 pushback questions
6. **Hiring manager notes** — pass vs strong pass differentiation
7. **Confidence Checklist** — boxed checklist of preparation items

### SQL Question Format (5-part, scenario-based)
*From SQL Handbook, pages 2-10 (Attendance scenario)*

1. **WHY INFOSYS ASKS THIS** — business/financial context rationale
2. **Sample Schema + Data** — table grids with realistic data rows
3. **Interview Questions & Solutions** — Q1, Q2... each with: query → result → explanation
4. **Explanation** — why the query works + sargability notes + follow-up notes
5. **Follow-up** — extension question with approach hint

### System Design Topic Format (7-part, sub-numbered)
*From System Design Vol 1, pages 5-11 (Encapsulation, Abstraction, Inheritance, etc.)*

Uses sub-numbering like `2.2.1`, `2.2.2`:
1. **Problem Statement** (2.2.1) — what problem this concept solves
2. **Professional Diagram** (2.2.2/2.2.3) — UML or architecture diagram
3. **Java 17 Implementation** (2.2.3) — code with line numbers
4. **Step-by-Step Dry Run** (2.2.4) — numbered execution trace
5. **Advantages** (2.2.5) — bulleted
6. **Limitations** (2.2.6) — bulleted
7. **Interview-Ready Spoken Answer (60-90 sec)** — spoken answer
8. **Follow-Up Questions & Answers** — Q/A bullet points

### LLD Case Study Format (5-part)
*From System Design Vol 2, pages 3-6 (Parking Lot, Library Management)*

13.1.1 Requirements — problem scope, constraints, use cases
13.1.2 UML Class Diagram — visual class structure
13.1.3 Java Skeleton — code outline
13.1.4 Relationships — association/aggregation/composition explanation
13.1.5 Interview Discussion — typical questions + expected responses

### Java Topic Format (8-part)
*From Java Interview Bible, pages 56-58 (Method Overloading)*

01. Concept — definition
02. Internal Working — how it works under the hood
03. Professional Visual Diagram — visual representation
04. Java Implementation — code with line numbers
05. Step-by-Step Execution — numbered trace
06. Common Interview Traps — Q→ / Why candidates fail:
07. Interview Ready Answer — 60-90 sec spoken answer (▶ marker)
08. Follow-up Questions — Q→ / A: pairs

## Document Architecture (Top-to-Bottom)

The Infosys handbooks follow a consistent top-level architecture:

```
Cover + "About This Book" (research methodology, how the book works)
Table of Contents
Chapter 0/1: Introductory (How Infosys Evaluates You, scoring framework, Green/Red flags)
Chapters 2-N: Topic Chapters (each with chapter intro "Why Infosys Asks This")
    Each chapter: "Score Yourself" checklist at start
    Each topic within chapter follows its format (9-part CS, 12-part DSA, etc.)
    Cross-Subject Scenarios (at end of CoreCS Part2)
"100 Most Probable Interview Questions" — categorized Q&A index (in SysDesign Vol 2)
Rapid Revision Cheat Sheet (tables, one-liners, comparison tables)
Final: "Interview Day Playbook" + "Day Before Tactics" + "FAQ/Edge Cases"
```

### Practice Link Requirement (User Preference)

Every DSA problem, CS concept, and SQL question in the generated guide must include a **practice/reading link** to an independent platform (LeetCode, GeeksforGeeks, InterviewBit, HackerRank, etc.) where the user can:
- Read the full problem statement
- Solve it themselves
- See editorial/explanation

**Format:** Add `[Practice on LeetCode](https://leetcode.com/problems/...)` or `[Read on GFG](https://www.geeksforgeeks.org/...)` at the end of each question's header or under the "Interview-Ready Answer".

**Link discovery strategy:** Search the problem name on the target platform. If the exact problem exists, link to it. If not, link to the closest canonical problem in the same pattern category.

## Key Structural Principles

1. **"Why asked" comes FIRST** — every topic starts with interviewer intent, not definition
2. **"Intuition before detail"** — conceptual explanation always precedes code/diagram
3. **"Spoken answers" for every topic** — every topic ends with a 60-90 sec rehearsable answer
4. **Follow-ups built in** — every topic includes Q/A pairs of likely interviewer pushback
5. **No isolated concepts** — every topic has "Similar Problems" or cross-references
6. **Chapter-level meta-content** — chapter intros explain why the topic matters, scoring framework, checklists
7. **Tiered answer depth** — 62 "full deep-dive" questions get complete treatment; 220 indexed total with concrete angles
8. **Rapid revision at the end** — cheat sheets with comparison tables and one-liners
9. **Playbook section** — day-before tactics, confidence checklists, recovery strategies
