# john-nelsongreat.github.io — the portfolio page

My own site: one HTML file, one stylesheet, one script. No framework, no build step, no web fonts, no
analytics, no network request of any kind. It is the deployed source of
<https://john-nelsongreat.github.io/>, so everything on it is a claim I have to be able to check.

**What this is.** A recruiter-facing portfolio of ten projects: eight project cards plus two featured
projects. It covers frontend engineering, data analysis, software testing and an in-progress Flask
platform rebuild. Demonstration businesses are labelled fictional, and the retail dataset is labelled
synthetic. BugPilot 1.x is linked as a public reference; BugPilot 2.0 is developed separately on the
owner's newer GitHub account.

## Run it

```bash
bash tools/verify.sh 1440 900      # desktop
bash tools/verify.sh 768 1024      # tablet
bash tools/verify.sh 390 844       # phone
bash tools/verify-live.sh 390 844  # the same assertions against the deployed URL
python tools/mutation-matrix.py    # prove every assertion can actually fail
bash tools/verify-evidence.sh      # re-derive every digest quoted below, no browser needed
```

`tools/verify.sh <w> <h> [target]` opens `tests/check.html` in headless Chrome or Edge, prints the
sha256 of the three files it graded before any verdict, and prints one line per assertion with the
number it used. The viewport is an iframe whose `width`/`height` attributes are honoured, so "390" is a
390 px layout box and not a 1280 px window cropped to 390. `--hide-scrollbars` is load-bearing: a
classic scrollbar takes 15 px out of the layout, so measuring with one and screenshotting without one
describes two different viewports.

## What is asserted

Twenty rows, each printing what it measured. The current project census is two featured projects plus eight cards (ten titled projects total).

| row | what it refuses to let rot |
| --- | --- |
| A01 | a missing `width=device-width`, which hands a phone a ~980 px virtual window |
| A02 | anything pushing the document wider than the window |
| A03 | a container butting up against the glass: every inset container is censused |
| A04 | a project silently disappearing from the census (2 featured + 8 cards + 10 titles) |
| A05 | a phone user with no way to reach the nav, and a stale open state at desktop width |
| A06 | a keyboard user with no visible position — and requires the focus to have actually landed |
| A07 | any visible link or button under 44 px tall |
| A08 | secondary text failing WCAG AA, measured against its real ancestor background |
| A09 | an image without dimensions, without alt text, or that never painted |
| A10 | a heading scale pinned in pixels instead of tracking the viewport |
| A11 | landmarks going missing and the skip link ceasing to be the first stop |
| A12 | the metadata a search engine and a link unfolder actually read |
| A13 | linking a repository that is not one of the eight confirmed public project repositories |
| A14 | a contact channel outside the approved set: one email, one WhatsApp number and the confirmed LinkedIn profile |
| A15 | loading anything the repository did not ship |
| A16 | presenting the synthetic dataset without labelling it synthetic |
| A17 | an uncaught error during the driven interactions |
| A18 | an in-page anchor pointing at an element that does not exist |
| A19 | the page needing JavaScript to be readable, which the colophon claims it does not |
| A20 | Escape failing to close the menu |

## Historical verification record

The detailed digests and browser runs below are the preserved December 2026 baseline for the earlier
portfolio version. They are historical evidence, not a claim that the refreshed page still has those
source hashes. `tools/verify-evidence.sh` checks that the historical append-only logs remain intact.
Current page behaviour and the updated project/repository census are checked separately by the browser
assertion suite and `.github/workflows/portfolio-checks.yml`.

## Checking the historical numbers without a browser

Every historical log digest quoted below is reproducible with `bash tools/verify-evidence.sh`, which recomputes each evidence log's whole-file hash and the hash of every earlier section at the byte offset it was published at. It exits non-zero if any preserved historical section moves. The instrument was
tested the same way as the others, on a copy of the tree: an extra byte on the end of `evidence/live.log`
reddens that file's whole-file row and nothing else, with all five earlier section offsets still green —
which is exactly the distinction append-only is drawing, since a section that ends earlier is untouched by
what follows it. One space added to `index.html` reddens the page row alone, and a deliberately wrong
expected constant reddens its own row. Each arm exits 1 with 29 passes and 1 failure, and putting that byte back turns the same copy green again.
Those three arms were
re-run on copies after the sixth live section and both seventh-run sections were pinned, so the arithmetic
describes the 30-row
instrument rather than the 25-row one it was first written against.

## Proving the assertions are not decoration

A green harness says nothing about the harness, so `tools/mutation-matrix.py` builds 25 control copies
under `tests/`, each re-introducing one real defect — the viewport tag dropped, the gutter set to zero,
the toggle wired to nothing, a private repository linked as though it were public, a web font added —
and requires the row that should catch it to go red on that copy.

Two arms gate the result. `_c0` is an **unmutated** copy carrying only the relative-path rewrite the
copies need: if it is not green, a red below it cannot be attributed to its defect and the run refuses.
Every needle must occur exactly once in its file: a patch that misses builds a "control" that is just
the real page, and its green score reads as a broken assertion instead of an un-applied patch.

The log is appended to `evidence/mutation-matrix.txt`. Rows that go red beyond the one under test are printed
rather than hidden — a disconnected toggle takes the focus row down with it, which is two findings, not
one. One arm is knowingly out of reach and is recorded as such: the reveal observer's callback runs
after the dumped document is read, so an error thrown inside it would never reach A17, and no control
was written that could not have reddened anything.

The log is append-only, and the *writer* enforces it: `tools/mutation-matrix.py` opens the
file in append mode, prints the size and sha256-16 of the bytes it preserved in the header of its own new
section, and re-reads the file afterwards to confirm nothing below the old end-of-file moved — a run that
did reports `REFUSED` instead of a log path. The guard exists because the writer used to truncate, and the
third run below destroyed the two published sections until they were restored from the commit and the new
section re-joined by hand. The guard has since been exercised by a real fourth run rather than only against a
copy: that run's own header records the preserved prefix as `11321 bytes, sha256 38c19d4a8a2343ee`, the three
earlier offsets still hash to their published values after it, and the run printed
`log: evidence\mutation-matrix.txt appended` instead of a `REFUSED` line. The fifth, sixth and seventh carry
the same header form in the log itself, each naming the prefix it preserved (`15465` / `e8afa2907dc68330`,
`19609` / `c3e68d4a9f8cfb7e`, `23753` / `5cc746e0ef37ea25`), and `tools/verify-evidence.sh` re-derives all six
of those offsets inside the file as it stands now.

Seven runs are on file, and each section begins with the exact bytes it graded. The first (whole file `3565`
bytes, sha256-16 `3d1b68432dfbde93`) graded `index.html a8b33c92faa2d6fa`; the second — after two content
edits, a corrected CI sentence on the CleanSheet card and a live-demo link on the Cognitive Performance Score
card — graded `index.html dc6a92b62a4d6868`; the third — after the retail card narrowed its live-formula
claim to the money figures and dropped SQL from its stack — graded `index.html 827c18f2f550d6af`; the fourth —
after the approved WhatsApp number and the Ibida training entry went in and A14 became an allow-list — graded
`index.html 98bb6792c6bc98c1`; the fifth — after that project was renamed to Tabelform, its repository became
public and A13's allow-list grew to six slugs — graded `index.html c58c5d950ba4d48a`; the sixth — after the
Tabelform card gained its `https://john-nelsongreat.github.io/tabelform/` live-demo link — graded
`index.html c774aae243a89d63`; the seventh — after the Crestline, Northgate and Ridgeway cards each gained a
live-demo link to their Pages deployments — graded `index.html 17952110ee0a20b6`. The first three ran 22
controls on an unchanged harness (`tests/check.html 418265aa4a6a858b`, `tools/verify.sh f23fce592dc71cf1`) and
killed **22/22**; the fourth ran three more against the rewritten A14 on `tests/check.html e3744a91073e0e55`
and killed **25/25**; the fifth re-ran all 25 against the rewritten A13 on `tests/check.html 2a2dda364f228129`
and killed **25/25**; the sixth and seventh re-ran the same 25 against the same harness on the new pages and
killed **25/25**. In all seven, baseline 20/20 at 1440×900 and 390×844 and `_c0` 20/20 at both with no other
row red. The joined file is 27,897 bytes, sha256-16 `2b7bb8979e8af307`; its first 3,565 bytes still hash to
`3d1b68432dfbde93`, its first 7,375 to `0d545bf0be30b380`, its first 11,321 to `38c19d4a8a2343ee`, its first
15,465 to `e8afa2907dc68330`, its first 19,609 to `c3e68d4a9f8cfb7e` and its first 23,753 to `5cc746e0ef37ea25`,
so each earlier run is verifiable inside the newer one.

Two controls reddened more than their own row in all seven runs (the disconnected toggle also took A06 and A20;
the renamed skip-link also took A07), which the log lists instead of hiding. `evidence/verify.log` is the
three-width harness run that the matrix baseline was compared against; it carries the same seven dated
runs (first section 8,443 bytes / `ce82986cab0e1e8a`, joined through the second 17,016 bytes /
`bc574b50a70fdcfa`, through the third 25,641 bytes / `a64662594bdb0138`, through the fourth 34,503 bytes
/ `b6cc21496d6c7557`, through the fifth 43,334 bytes / `af21a639e2da005a`, through the sixth 52,152 bytes /
`bfdb951379e903e6`, whole file 61,032 bytes / `0c4863ca44227265`, twenty-one `SCORE 20/20` lines in all).

## The deployed page is the page that was graded

`tools/verify-live.sh` points the same harness at `https://john-nelsongreat.github.io/` instead of the
working tree, and prints the sha256 of each served file beside the local one before it scores anything.
Six runs are on `evidence/live.log`, append-only like the matrix log (first section 7,322 bytes /
`2db02b372d98a005`, joined through the second 15,075 bytes / `885a5149c53b08f2`, through the third 22,737
bytes / `0a58db202ba38606`, through the fourth 30,872 bytes / `d0701d608b38b952`, through the fifth 39,036
bytes / `415c921355514905`, whole file 47,125 bytes / `ec67343a3a4d1c32`, twelve `SCORE 20/20` lines in all).
All six: every served byte identical to the file the working-tree harness graded, the seven project images
and the icon returned at their committed sizes, and **20/20 at 1440×900 and at 390×844** in a real browser
over the network. The second run records the share image on its own line, because `og:image` is a `<meta>`
the asset loop does not read: `assets/og-cover.jpg` served 63,945 bytes at the committed digest. The fourth,
fifth and sixth record that line again with the hash on both sides — `a3ce8946eec298c7` served,
`a3ce8946eec298c7` local. The third run graded commit `0ecf73d` (`index.html 827c18f2f550d6af`); the fourth
graded commit `e065146` (`index.html 98bb6792c6bc98c1`); the fifth graded commit `d9479e8`
(`index.html c58c5d950ba4d48a`); the sixth graded commit `24efb03` (`index.html 17952110ee0a20b6`), which is
the page the site serves.

How those bytes got served is worth recording because the gap was measured, not assumed. `1c485e3` added the
Tabelform live-demo link and `bfd32db` pinned its evidence, which left the site serving
`index.html c774aae243a89d63` (21,489 bytes, confirmed from
`https://raw.githubusercontent.com/john-nelsongreat/john-nelsongreat.github.io/main/index.html` on
2026-12-05). `24efb03` added the Crestline, Northgate and Ridgeway live-demo links, taking the page to
`index.html 17952110ee0a20b6` (22,006 bytes, `styles.css` and `app.js` unchanged) — the bytes the seventh
harness run scored **20/20 at 1440×900, 768×1024 and 390×844** and the seventh matrix run killed **25/25**
against, on the same harness the sixth ran. The first fetch of the deployed page after that push returned the
*old* digest, and the new one appeared on the next poll; both live runs were started only after the served
bytes matched the tree, so `evidence/live.log`'s sixth section grades the deployed `24efb03` page rather than
the one before it.

What is **NOT** on file: a live run at 768×1024. The deployed claim is graded at the two widths the harness
was written for, and the tablet width is proved against the working tree only. Earlier the same day this
machine could not reach the site at all — `john-nelsongreat.github.io:443`, `pages.github.com` and the Fastly
addresses failed with `curl` (7)/(28) while `github.com`, `api.github.com` and `raw.githubusercontent.com`
connected normally, and those two failed attempts were kept in scratch as superseded rather than appended as a
green section, because an empty harness log that exits zero proves nothing. Connectivity returning is why the
caveat above is gone, not licence to widen the claim. Re-run both widths after any commit that touches the
three graded files, append the section, and re-pin `tools/verify-evidence.sh`; that is the difference between
"the repository is correct" and "what a visitor receives is correct"
— a redirect, an uncommitted edit or a missing asset would move one of those numbers.

## Deliberate omissions, guarded rather than remembered

- **Contact is a closed set, not a ban.** The page carries the two approved channels and nothing else: the
  email address and one WhatsApp number (`wa.me/2348078709380`, added 2026-12-04 on the owner's
  instruction — it had been declined in every earlier round, and the CV has always carried it). A14 used to
  refuse *any* run of nine or more digits once spacing is removed, which is the wrong rule now that the
  approved number is itself thirteen digits, so the row compares against the approved values instead of
  against a length. Six controls attack it: a spaced number in the contact block, a `tel:` link, a LinkedIn
  profile, an off-list WhatsApp number, a second WhatsApp link beside the approved one, and an unapproved
  `mailto:`. The row still refuses a `tel:` link, any second social profile, and any social profile other than the exact confirmed LinkedIn URL.
- **LinkedIn is now confirmed.** The exact profile URL supplied by the owner is included in the contact section and structured profile metadata. A14 permits only that exact LinkedIn URL; its `c14c` control now adds an unapproved Instagram profile and must turn the row red.
- **Private repositories are not linked.** Two cards say plainly that the source is private and
  available on request. A13 is an allow-list of eight public project repositories across the two GitHub accounts, verified by fetching each
  one, rather than a deny-list — naming the private slugs in a public file would disclose that they
  exist. The row collects links under `github.com/john-nelsongreat/` only, which is the population the
  claim is about; a link to someone else's repository is not a disclosure of mine. That scope was
  found, not designed: the first version of the `c13` control pointed at a repository belonging to
  another owner and survived the run, which is what showed the row was never looking at that shape.
- **No invented numbers.** The experience section holds the one placement I have actually had, plus the
  Excel training course where I learnt it (Ibida Global Tech — no dates, certificate, grade or project
  count is claimed for it, because none were recorded). The page says no metrics were fabricated rather
  than implying a track record.

## Portfolio catalogue on this branch

The proposed portfolio contains ten projects: Northgate Cycle Works, Ridgeway Quote Form, Crestline Property
Management, Retail Performance Analysis, BugPilot 1.x, Tabelform, Cognitive Performance Score, Accelerate,
ACME Workshop and Survey Platform Rebuild. Eight public project repositories are linked across
`john-nelsongreat` and `greatnelsonjohn`; private source remains clearly labelled and is not linked as if it
were public. BugPilot 2.0 is distinguished from the public V1 reference. The secondary GitHub profile is
linked as the current development account. The owner-confirmed LinkedIn profile is included in the proposed
contact section. These changes remain on the feature branch until the pull request is accepted and merged.

## Files

| path | what it is |
| --- | --- |
| `index.html` | the page: hero, work, about, skills, experience, contact |
| `styles.css` | tokens, fluid type, two breakpoints (720 px, 1040 px), reduced-motion and high-contrast blocks |
| `app.js` | the menu, the reveal observer, the year — progressive enhancement only |
| `assets/` | screenshots of the projects themselves, resized from the originals, plus the share image |
| `tests/check.html` | the 20 assertions |
| `tests/_cNN/` | the control copies — build output, gitignored |
| `tools/verify.sh` | one viewport per run, digest-pinned |
| `tools/verify-live.sh` | the same assertions against the deployed URL |
| `tools/verify-evidence.sh` | re-derives preserved historical evidence-log digests; current behaviour is checked in CI |
| `tools/mutation-matrix.py` | the control copies, the kill list, and the append-only log writer |
| `evidence/verify.log` | seven dated three-width harness runs, append-only |
| `evidence/live.log` | six dated runs against the deployed URL, served digests included, the newest grading the page the site serves |
| `evidence/mutation-matrix.txt` | seven dated matrix runs: pins, both gating arms, the kill list |

## Known limits

The harness measures layout and behaviour at three widths in one browser engine. It does not check
paint timing, it does not run on a real device, and the reveal animation is graded by eye, not by
assertion. `prefers-contrast: more` has a CSS block but no assertion behind it.
