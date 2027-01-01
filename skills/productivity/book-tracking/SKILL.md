---
name: book-tracking
description: "Sync book reading between Notion Books DB and Hardcover."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
prerequisites:
  commands: [terminal]
metadata:
  hermes:
    tags: [books, reading, hardcover, notion, sync]
    related_skills: [notion-page-editing, cron-scheduler]
---

# Book Reading Record Sync: Notion Books DB + Hardcover

## When to Use

The user wants to mark books as read/in-progress/want-to-read across two systems:
- **Notion Books DB** — the source of truth for the Brain page reading list (DB id `25152a9c-5a3d-8071-b432-e58a3ef167a0`)
- **Hardcover** — a social reading app with a full GraphQL API behind its website and mobile apps

Use when the user says they finished, started, or want to read a book, or when you need to reconcile counts between the two systems.

## Credentials

Two API tokens are required, both configured in the user's environment and set by the user themselves — never pass tokens through chat:
- Hardcover token — personal access token from `hardcover.app/account/api` (post-Aug-2026 tokens have scopes and expiry; give read+write)
- Notion token — the API key already configured in the environment

Source the environment file before every API call.

## Procedure

### Step 1 — Authenticate with Hardcover

`POST https://api.hardcover.app/v1/graphql` with header `Authorization: Bearer $HARDCOVER_TOKEN` and `Content-Type: application/json`.

Verify with:
```graphql
query { me { id username } }
```
Expected: `data.me[0].id` and `data.me[0].username`. `me` returns `user_books` as a **LIST** (`data.me[0].user_books`), not an object.

### Step 2 — Search Hardcover catalog for a book

```graphql
query($q:String!){ search(query:$q, query_type:"book", per_page:10) { results error } }
```
`results` is `jsonb`; navigate `results.hits[].document`. Fields: `id`, `title`, `author_names`, `pages`, `isbns`, `release_year`.

**Pitfall:** `search` can match wrong editions — study guides, non-ASCII translations, or wrong-author entries. Always verify `author_names` contains the expected author, `title.isascii()` is true for English books, and prefer the hit with highest fuzzy score (≥0.80).
**Pitfall:** Hardcover search can return empty `results` on the first attempt for a valid title. Retry the same query up to 3 times with ~1.5s backoff before concluding no match exists — an empty hit list is not a "not found" signal.
**Pitfall:** Before `insert_user_book`, check `me { user_books { book_id book { title } } }` to avoid creating a duplicate row for a book already in the library.

### Step 3 — Insert a book into Hardcover library

```graphql
mutation($o:UserBookCreateInput!){ insert_user_book(object:$o){ error id user_book { id status_id book { title } } } }
```
`UserBookCreateInput` fields used: `book_id` (Int, required), `status_id` (Int), `read_count` (Int, set to 1 when marking Read).

**Pitfall:** `insert_user_book` auto-sets `finished_at = today` for Read status. To backfill a historical finish date, use Step 5 instead.

Status ID mapping:
| ID | Label | Meaning |
|---|---|---|
| 1 | Want to Read | Not started, queued |
| 2 | Currently Reading | In progress |
| 3 | Read | Completed |
| 4 | Paused | Started, on hold |
| 5 | Did Not Finish | Started, abandoned |
| 6 | Ignored | Excluded from tracking |

### Step 4 — Set finish date and page progress

```graphql
mutation($ub:Int!, $dd:[DatesReadInput!]!){ upsert_user_book_reads(user_book_id:$ub, datesRead:$dd){ error user_book_id } }
```
`datesRead` is a **list** — pass `[{ finished_at, progress_pages, ... }]`, not a bare object. `DatesReadInput` fields used: `finished_at` (date), `progress_pages` (Int), `progress_seconds` (Int), `started_at` (date).

**Pitfall:** `datesRead` expects `[DatesReadInput!]!`, not `DatesReadInput!`. A single object fails validation; wrap it in an array.
**Pitfall:** `update_user_book_read` (Step 5) takes a single `DatesReadInput!` object — do not confuse the two signatures.
**Pitfall:** For backfilled historical reads, call this immediately after `insert_user_book` to overwrite the auto-set today date.

### Step 5 — Correct a historical finish date

```graphql
mutation($id:Int!, $o:DatesReadInput!){ update_user_book_read(id:$id, object:$o){ error id } }
```
`id` is the `user_book_read` id (from querying `user_books[].user_book_reads[].id`), not the user_book id.

### Step 6 — Query Notion Books DB

`POST https://api.notion.com/v1/databases/<DB_ID>/query` with **Notion-Version: 2022-06-28**.

**Pitfall:** Notion-Version `2025-09-03` returns `invalid_request_url` for database queries and row writes. Use `2022-06-28` for all DB operations (`/databases/{id}/query`, `/pages`). Use `2025-09-03` only for page markdown GET/PATCH.

Properties: `Book name` (title), `Status` (status: Not started / In progress / Done), `Progress` (number), `Priority` (select), `AI summary`, `Genre`.

### Step 7 — Create or update a Notion row

Create:
```json
POST /pages
{"parent":{"database_id":"<DB_ID>"},"properties":{"Book name":{"title":[{"text":{"content":"<Title>"}}]},"Status":{"status":{"name":"Done"}},"Progress":{"number":<pages>}}}
```

Update:
```json
PATCH /pages/<PAGE_ID>
{"properties":{"Status":{"status":{"name":"Done"}},"Progress":{"number":<pages>}}}
```

**Pitfall:** Status options CAN be added via the API. `PATCH /databases/<DB_ID>` with {"properties":{"<Prop>":{"status":{"options":[{"name":"<existing>"},{"name":"<new>"}]}}}} extends the options list — every existing option must be included or it is dropped. Use this to add Paused / Stopped-DNF / Ignored before syncing those Hardcover labels.

### Step 8 — Update the Brain page

Brain page id: 44452a9c-5a3d-819f-acda-ec284443549d. Read with GET /pages/{id}/markdown (Notion-Version: 2025-09-03), update the counts string (N done · M in progress · K not started) and the Done list manually with PATCH /pages/{id}/markdown body {type: replace_content, replace_content: {new_str: ...}}. Counts are not auto-computed. Append parked categories below the Done list when they exist: a title line with — paused or — stopped / DNF for each parked book, then a blank line, then the existing section marker. If paused/DNF counts are nonzero, add them to the counts line too (e.g., 1 paused · 1 stopped / DNF).

### Step 9 — Verify both sides

Re-query Hardcover `me { user_books { status_id book { title } user_book_reads { progress_pages finished_at } } }` and Notion DB query. Confirm counts match where expected.

### Test section

## Pitfalls (generalizable)

- `me.user_books` is a list — always index `[0]` before accessing `user_books`.
- `insert_user_book` sets `finished_at = today` for Read books; backfill historical dates with `update_user_book_read` using `DatesReadInput`.
- Hardcover search can match non-ASCII or wrong-author editions — verify `author_names` and `title.isascii()` before inserting.
- Notion API v2025-09-03 rejects database write endpoints; use v2022-06-28 for `/databases/{id}/query` and `/pages`.
- Notion Status options CAN be created via API — `PATCH /databases/<DB_ID>` with {"properties":{"<Prop>":{"status":{"options":[{"name":"<existing>"},{"name":"<new>"}]}}}}; include all existing options or they are dropped.
- Notion database rows can be deleted via `DELETE /blocks/<PAGE_ID>`; it is irreversible. Dedupe titles by fuzzy core-title match (≥0.88, stripping subtitles after `:` and parentheticals like `(Hunger Games Book 2)`) before deleting duplicates, keeping the row whose Status matches Hardcover truth.
- Brain page counts are manual text — update them after every sync batch.

## Related

- `notion-page-editing` — block-level editing of Notion pages (links, text) via API.
- `cron-scheduler` — set up a recurring sync job if the user wants automatic Hardcover ↔ Notion reconciliation.
