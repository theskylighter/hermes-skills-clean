# Building Runnable Practice Exercises From a Guide Module

Some topics are far better revised by *doing the thing* than by reading about it. A
frontend/web round whose prep material is a wall of prose is a wall the user cannot
revise from: they need the defect in front of them and the fix one keystroke away.
Use this reference when the user asks to turn problems already established in a
guide module into runnable, self-contained exercises.

## The core mechanic — commented solutions, not hidden ones

The exercise is a page that **renders, looks deliberate, and is visibly broken**.
The fix sits at the exact spot in the file as a commented-out line. The user opens
the page, sees the defect, uncomments one or two lines, and watches it work.

```
<!-- TASK: add aria-valuetext to the slider container div. Uncomment the line below. -->
<!-- <div class="slider-container" aria-valuetext="$0 to $2,000"> -->
<div class="slider-container">
```

```javascript
function toggleModal() {
  const modal = document.querySelector(".modal");
  // Uncomment the line below to make the modal visible.
  // modal.classList.remove("hidden");
}
```

Two hard rules, both violated by an unverified build:

1. **Every page must render and look presentable with ALL solutions commented out.**
   If uncommenting would reveal a blank page or a bare skeleton, the exercise is
   broken — there is nothing to look at and nothing to fix.
2. **Comment out ONLY the lines that must change.** Never a whole function, never
   the boilerplate, never a `/* SOLUTION */` banner around a block. Use the comment
   syntax native to each file (`<!-- -->`, `/* */`, `//`).

Use the file language for comments. Keep the layout so the commented line sits
directly above or beside the live line it replaces.

## Faithfulness

Reproduce the assessment's own wording verbatim — do not tidy, extend, or
"improve" a real question. The point is to rehearse the real paper. Keep any
ambiguity the source has rather than silently resolving it in the question text.

The one permitted addition is a single HTML comment at the top of `index.html`
carrying the question text as the assessment states it, standing in for the
question paper. Do **not** add a README, instructions file, or self-check
checklist unless asked: the assessment gives the candidate nothing extra, so
neither should the exercise.

## Structure

One folder per problem, each with `index.html`, `style.css`, `script.js`. No
build step, no dependencies, no frameworks — the user opens `index.html` directly.
Link `style.css` in `<head>`, load `script.js` at the end of `<body>`.

Styling must look **deliberately designed**, not debug output: coherent palette,
sensible spacing, a real page structure. A page that looks broken because the
exercise is broken is the failure; a page that looks broken because the CSS is
missing is a worse one, because the user cannot tell which they are looking at.

One clear visible defect per page. Not several, not a subtle one.

## Delegating the build to a CLI coding agent

Use OpenCode (`skill_view('opencode')` for its interface) with a written spec plus
a separate source-notes file holding the verbatim question text. Two things make
this reliable:

**Write the spec to disk, not just into the prompt.** Two files — a spec of
structure/rules, and a source-notes file of verbatim question text — let you
re-dispatch the remainder without re-deriving context, and let you audit the
build against the spec afterwards.

**Long builds need background dispatch and a second pass.** A bounded `opencode
run` that exceeds the foreground timeout is killed mid-build and leaves a
**partially populated tree** — folders created, files missing. Treat the timeout as
"some subset exists", then dispatch a follow-up naming the folders that still lack
files and telling the agent explicitly not to rebuild the finished ones. Verify by
counting, not by trusting the summary:

```bash
for d in */; do printf "  %-34s %s files\n" "$d" "$(ls "$d" | grep -cE '\.(html|css|js)$')"; done
```

Model selection: check `opencode models` for what the configured providers
actually expose, and prefer a free-tier model when a paid provider's quota is
exhausted. A quota refusal names its own retry window — that is a reason to switch
models, not to abandon the task.

## Verify the agent's output yourself — bug classes to expect

An agent's closing summary claims its work was verified. Check it anyway; a build
can report success while shipping any of these:

1. **The solution left live.** The lines that do the real work stay uncommented,
   with a commented duplicate below them. Uncommenting then changes nothing, so
   the page already works and there is no defect to find. This defeats the entire
   exercise.
2. **No defect at all.** A collision between the exercise's intended bug and
   incidental markup makes the bug not reproduce — e.g. an exercise teaching
   `querySelector('.btn')` returning `null`, where the element still carried
   `class="btn"` so the selector succeeded and the form worked. When introducing
   a selector-mismatch defect, check nothing else in the HTML supplies the
   selector the code is (wrongly) using, and check no other element matches it.
3. **A syntax error in explanatory prose.** Documentation pages describing an
   injection or XSS defect often *write the payload literally* — a bare
   `<script>` inside a `<code>` block is parsed as a real script tag and throws.
   Escape prose payloads (`&lt;script&gt;`). Note the same text is safe inside an
   HTML comment and unsafe inside body content; check which context each
   occurrence is in.
4. **A guard clause swallowing the defect.** Wrapping a broken listener in
   `if (el) { el.addEventListener(...) }` prevents the `TypeError`, so the page
   silently no-ops instead of visibly breaking and the intended lesson never fires.
   Let the exception actually throw.
5. **Two alternative fixes colliding on one binding.** Offering "correct the selector"
   and "use `getElementById`" as two commented lines that each read `const btn = ...`
   means uncommenting either redeclares `btn` against the live line
   (`Identifier 'btn' has already been declared`). Give alternatives distinct names, or
   instruct the reader to comment out the buggy line first and pick exactly one.
6. **The same defect at two sites, only one labelled.** A loose comparison in both a
   table renderer and a custom tester means fixing only the labelled site leaves the
   second silently wrong while the first now looks correct. Label every site and say
   explicitly that both change.

Mechanical first pass, then behavioural:

```bash
node --check script.js                                   # per folder
pdftotext -layout f.pdf - | grep -c '<distinctive string>' # content actually landed
```

## Behavioural verification — the test that matters

Parsing proves the files are valid; it does not prove the exercise works. Drive a
real browser (`scripts/practice_page_verifier.py`, Playwright) and assert the page
is **broken as shipped** — that is the entire point — and that the defect is the
one intended:

- fresh browser context per page, so no state carries over between checks;
- capture `pageerror` per page; for a "clicking does nothing" exercise a
  `TypeError` in the console is the **expected** result, not a fault;
- simulate the click/interaction that triggers the defect and assert the UI did
  not change;
- then apply the commented solution and assert the UI *does* change.

Two probe traps that produce false alarms:

- **A CSS transition masks computed style.** Reading `getComputedStyle(el).opacity`
  in the same tick as a class change returns the pre-transition value. Read
  `visibility`/`opacity` after a short wait, or assert on the class list.
- **Hiding via `opacity`/`visibility` is not `display`.** A probe asserting
  `display === 'none'` on a hidden element reports "still visible" when the
  element is in fact correctly hidden. Read the properties the CSS actually sets.

A `SecurityError` when reading `cssRules` is the `file://` sandbox refusing
cross-origin introspection, not a stylesheet that failed to load. Confirm the
CSS applied by reading computed styles of a styled element rather than by
enumerating rules.

Note also that a local vision model reads these pages unreliably — it will
describe a page that is not the one on screen. Trust computed styles, screenshots
you can read, and DOM assertions over a vision model's narration of a UI.

### Write the expected value from the exercise's purpose, not from the current output

A probe that reports a failure is not evidence the page is broken. Probes lie in
predictable ways, and each one sends you to "fix" correct code if you believe it:

- **Inverted expectation.** An exercise demonstrating `==` vs `===` must show its two
  result columns *differing* once strict equality is applied. Asserting they should
  *agree* inverts the test and condemns a correct page.
- **Wrong element indexed.** In a comparison table `td[0]` is often the expression while
  `td[1]`/`td[2]` hold the two results. Comparing `td[0]` against `td[1]` reports a
  difference on every row no matter what the code does.
- **Key-name mismatch.** Probing for `aria-valuetext` when the probe returns the key
  `aria` fails on a value that is plainly present.

Derive the expected value from what the exercise is *for*, then check it in the
simplest possible probe before folding it into the full run. When a failure survives
that, it is a real page defect.

### State verification coverage explicitly

Report what was checked and at what depth — "rendered in a fresh browser context and
behaviourally verified (defect present as shipped, fix repairs it) on 8/8 folders" —
not a bare "verified". Structural-only passes catch a fraction of what a behavioural
pass does, and an unqualified claim reads as full coverage. Partial coverage found
later costs more trust than the original gap did.

## Scope the ask before building

Confirm with the user, in one round: which problems become folders, how faithful
the reproduction must be, and whether the solution is commented in place or
commented as a labelled block. These change the build, and discovering the answer
after 8 folders exist means redoing them.
