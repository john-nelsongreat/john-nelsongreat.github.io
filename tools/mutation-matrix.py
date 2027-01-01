#!/usr/bin/env python3
"""Prove that every portfolio assertion is capable of failing.

A green harness on its own says nothing about the harness - a row that can only
ever print PASS is a caption, not a check. So each control below re-introduces one
real defect into a full copy of the page (the viewport tag dropped, the toggle
disconnected, the muted colour lightened, a private repository linked as if it
were public) and the assertion that is supposed to catch it has to go red on that
copy and stay green on the real page.

Two arms make the result mean something:
  * c0 is an *unmutated* copy, carrying only the path rewrite the copies need. If
    c0 is not 20/20, the copy mechanism itself is broken and every red below is
    unattributable, so the run refuses.
  * every needle must occur exactly once in its file. A mutation whose needle is
    absent builds a "control" that is just the real page, and its green score
    would read as a broken assertion instead of an un-applied patch.

Extra rows going red alongside the target row are reported, not hidden: a defect
that breaks three guarantees is three findings, not one.

One arm is knowingly out of reach and is recorded here rather than papered over
with a control that could never redden: the reveal observer's callback runs after
the dumped document is read, so an error thrown inside it is invisible to A17.
A17 therefore covers only the interactions this harness drives synchronously - the
toggle click, the Escape keydown and the focus call. The animation itself is
graded by eye in the served page, not by this instrument.

usage: python tools/mutation-matrix.py       (appends to evidence/mutation-matrix.txt)
"""
import datetime
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys

FILES = ["index.html", "styles.css", "app.js"]
LOG = os.path.join("evidence", "mutation-matrix.txt")
ROWS = 20

# Applied to every copy, mutated or not, so a page living in tests/_cN/ still
# loads the same images and favicon from the repository root.
COPY_REWRITES = [
    ('src="assets/', 'src="../../assets/'),
    ('href="favicon.svg"', 'href="../../favicon.svg"'),
]

# (control, the defect, width, height, file, needle, replacement, expected red row)
CONTROLS = [
    ("c01", "the viewport declaration is dropped, so a phone emulates ~980px",
     390, 844, "index.html",
     '<meta name="viewport" content="width=device-width, initial-scale=1">',
     '<!-- viewport declaration removed -->', "A01"),
    ("c02", "a min-width on the header pushes the document past the window",
     390, 844, "styles.css",
     "img { max-width: 100%; height: auto; display: block }",
     "img { max-width: 100%; height: auto; display: block }\n\n.bar { min-width: 1400px }",
     "A02"),
    ("c03", "the gutter collapses to zero, so text butts up to the glass",
     390, 844, "styles.css",
     "  --gutter: clamp(1.15rem, 4.5vw, 3rem);",
     "  --gutter: 0rem;", "A03"),
    ("c04", "the Accelerate project card loses its class and silently leaves the census",
     1440, 900, "index.html",
     '<article class="card card-text">\n          <div class="card-body">\n            <h3>Accelerate</h3>',
     '<article class="cardtext">\n          <div class="card-body">\n            <h3>Accelerate</h3>', "A04"),
    ("c05", "the menu button is wired to nothing, so a phone cannot reach the nav",
     390, 844, "app.js",
     "      setMenu(button.getAttribute('aria-expanded') !== 'true');",
     "      void 0; // the toggle, deliberately disconnected", "A05"),
    ("c06", "the focus ring is thinned to 1px dotted",
     1440, 900, "styles.css",
     "  outline: 3px solid var(--accent);",
     "  outline: 1px dotted var(--accent);", "A06"),
    ("c07", "the metadata links lose their padding, back to a 23px tap target",
     1440, 900, "styles.css",
     "  display: inline-block;\n  padding: .85rem .15rem;\n  margin: -.85rem -.15rem;",
     "  display: inline-block;", "A07"),
    ("c08", "the muted colour is lightened until secondary text fails AA",
     1440, 900, "styles.css",
     "  --muted: #5b6b73;",
     "  --muted: #c3ccd1;", "A08"),
    ("c09", "one image ships without width and height, so the layout jumps",
     1440, 900, "index.html",
     '<img src="assets/cps.jpg" width="640" height="400" loading="lazy"',
     '<img src="assets/cps.jpg" loading="lazy"', "A09"),
    ("c10", "the h1 is pinned in pixels instead of scaled to the window",
     1440, 900, "styles.css",
     "h1 { font-size: clamp(2.05rem, 1.3rem + 3.6vw, 3.5rem); letter-spacing: -.015em }",
     "h1 { font-size: 30px; letter-spacing: -.015em }", "A10"),
    ("c11", "the skip link is renamed and stops being the first stop",
     1440, 900, "index.html",
     '<a class="skip" href="#work">Skip to the work</a>',
     '<a class="skiplink" href="#work">Skip to the work</a>', "A11"),
    ("c12", "the title runs past the length a search result will display",
     1440, 900, "index.html",
     "<title>John-Nelson Great Chimkarilam — Software Developer &amp; Data Analyst</title>",
     "<title>John-Nelson Great Chimkarilam — Software Developer, Web Development and Data Analysis in Port Harcourt, Nigeria</title>",
     "A12"),
    ("c13", "a private repository is linked as though it were public",
     1440, 900, "index.html",
     '<p class="links"><a href="https://iq-tester-lake.vercel.app">Live demo</a> <span aria-hidden="true">·</span> TypeScript · SQL · PostgreSQL <span aria-hidden="true">·</span> <span class="private">repository is private — source available on request</span></p>',
     '<p class="links"><a href="https://iq-tester-lake.vercel.app">Live demo</a> <span aria-hidden="true">·</span> TypeScript · SQL · PostgreSQL <span aria-hidden="true">·</span> <a class="private" href="https://github.com/john-nelsongreat/not-a-public-repository">repository</a></p>',
     "A13"),
    ("c14a", "a phone number written with spaces appears in the contact block",
     1440, 900, "index.html",
     '<li><span class="label">Location</span> Port Harcourt, Rivers State, Nigeria</li>',
     '<li><span class="label">Phone</span> 0701 234 5678</li>\n'
     '          <li><span class="label">Location</span> Port Harcourt, Rivers State, Nigeria</li>',
     "A14"),
    ("c14b", "a tel: link is added, digits only inside the href",
     1440, 900, "index.html",
     '<li><span class="label">Location</span> Port Harcourt, Rivers State, Nigeria</li>',
     '<li><span class="label">Phone</span> <a href="tel:07012345678">Call me</a></li>\n'
     '          <li><span class="label">Location</span> Port Harcourt, Rivers State, Nigeria</li>',
     "A14"),
    ("c14c", "an unapproved Instagram profile is linked",
     1440, 900, "index.html",
     '<li><span class="label">Location</span> Port Harcourt, Rivers State, Nigeria</li>',
     '<li><span class="label">Instagram</span> <a href="https://www.instagram.com/someone/">profile</a></li>\n'
     '          <li><span class="label">Location</span> Port Harcourt, Rivers State, Nigeria</li>',
     "A14"),
    ("c14d", "the WhatsApp link carries a number other than the approved one",
     1440, 900, "index.html",
     '<li><span class="label">WhatsApp</span> <a href="https://wa.me/2348078709380">+234 807 870 9380</a></li>',
     '<li><span class="label">WhatsApp</span> <a href="https://wa.me/2348011112222">+234 801 111 2222</a></li>',
     "A14"),
    ("c14e", "a second WhatsApp link is published beside the approved one",
     1440, 900, "index.html",
     '<li><span class="label">WhatsApp</span> <a href="https://wa.me/2348078709380">+234 807 870 9380</a></li>',
     '<li><span class="label">WhatsApp</span> <a href="https://wa.me/2348078709380">+234 807 870 9380</a></li>\n'
     '          <li><span class="label">WhatsApp (work)</span> <a href="https://wa.me/2348078709380">+234 807 870 9380</a></li>',
     "A14"),
    ("c14f", "an email address that was not approved is linked",
     1440, 900, "index.html",
     '<a class="btn" href="mailto:greatnelsonjohn21@gmail.com">Email me</a>',
     '<a class="btn" href="mailto:someone.else@example.com">Email me</a>',
     "A14"),
    ("c15", "a web font is loaded from a CDN",
     1440, 900, "index.html",
     '<link rel="icon" href="favicon.svg">',
     '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600">\n'
     '<link rel="icon" href="favicon.svg">', "A15"),
    ("c16", "the synthetic dataset stops saying it is synthetic",
     1440, 900, "index.html",
     "<strong>The data is synthetic</strong>",
     "<strong>The data is validated</strong>", "A16"),
    ("c17", "the keydown handler throws after doing its work",
     1440, 900, "app.js",
     "      if (event.key === 'Escape') { setMenu(false); }",
     "      if (event.key === 'Escape') { setMenu(false); }\n"
     "      window.demoAbsentNode.setAttribute('data-threw', 'yes');", "A17"),
    ("c18", "a nav link points at an id that does not exist",
     1440, 900, "index.html",
     '<li><a href="#experience">Experience</a></li>',
     '<li><a href="#jobs">Experience</a></li>', "A18"),
    ("c19", "the no-JavaScript fallback is deleted",
     390, 844, "styles.css",
     "html:not(.js) #nav { display: block }\nhtml:not(.js) .menu-btn { display: none }",
     "/* the no-JS fallback, deliberately removed */", "A19"),
    ("c20", "Escape stops closing the menu",
     390, 844, "app.js",
     "      if (event.key === 'Escape') { setMenu(false); }",
     "      if (event.key === 'never') { setMenu(false); }", "A20"),
]


def sha16(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def append_log(lines):
    """Append this run under a dated header; never rewrite bytes already published.

    Earlier runs are cited by digest in README.md, and the writer that truncated
    the file instead of appending to it destroyed two of them. So the append is
    re-read and the preserved prefix is compared byte for byte before the run is
    allowed to report a log path.
    """
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    prior = b""
    if os.path.exists(LOG):
        with open(LOG, "rb") as fh:
            prior = fh.read()
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    head = [
        "## Matrix run appended %s by tools/mutation-matrix.py" % stamp,
        "## Prior file: %d bytes, sha256 %s. Those bytes are preserved unchanged below."
        % (len(prior), hashlib.sha256(prior).hexdigest()[:16] if prior else "empty (first run)"),
    ]
    if not prior or prior.endswith(b"\n\n"):
        sep = ""
    elif prior.endswith(b"\n"):
        sep = "\n"
    else:
        sep = "\n\n"
    payload = sep + "\n".join(head) + "\n\n" + "\n".join(lines) + "\n"
    with open(LOG, "ab") as fh:
        fh.write(payload.encode("utf-8"))
    with open(LOG, "rb") as fh:
        now = fh.read()
    if now[:len(prior)] != prior:
        return False, len(now), hashlib.sha256(now).hexdigest()[:16]
    return True, len(now), hashlib.sha256(now).hexdigest()[:16]


def run_verify(w, h, target):
    proc = subprocess.run(["bash", os.path.join("tools", "verify.sh"), str(w), str(h), target],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = proc.stdout + proc.stderr
    rows = dict(re.findall(r"^(A\d\d) (PASS|FAIL) \|", out, re.M))
    score = re.findall(r"^SCORE (\d+)/(\d+)", out, re.M)
    return out, rows, (score[0] if score else None)


def grade(rows, want):
    red = sorted(k for k, v in rows.items() if v == "FAIL")
    if not rows:
        return "INVALID", ["harness printed no verdict rows"]
    if len(rows) != ROWS:
        return "INVALID", ["only %d of %d rows reported" % (len(rows), ROWS)]
    ok = want in red
    return ("KILLED" if ok else "SURVIVED"), red


def main():
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    lines = []

    def emit(s=""):
        lines.append(s)
        sys.stdout.buffer.write((s + "\n").encode("utf-8", "replace"))

    sources = {}
    for name in FILES:
        with io.open(name, encoding="utf-8") as fh:
            sources[name] = fh.read()

    emit("mutation matrix for the portfolio assertion harness")
    emit("graded sources: " + "  ".join("%s=%s" % (n, sha16(n)) for n in FILES))
    emit("harness: tests/check.html=%s  tools/verify.sh=%s"
         % (sha16(os.path.join("tests", "check.html")), sha16(os.path.join("tools", "verify.sh"))))
    emit()

    problems = []
    for cid, why, w, h, fname, needle, repl, want in CONTROLS:
        n = sources[fname].count(needle)
        if n != 1:
            problems.append("%s (%s: needle found %d times, want 1)" % (cid, fname, n))
        if needle == repl:
            problems.append("%s (replacement equals needle)" % cid)
    if problems:
        emit("REFUSED: " + "; ".join(problems))
        return 2
    emit("needle census: %d controls, every needle present exactly once" % len(CONTROLS))

    # The real page must be green at both measured widths, or there is nothing to
    # attribute a control's redness to.
    baseline = {}
    for w, h in ((1440, 900), (390, 844)):
        out, rows, score = run_verify(w, h, "../index.html")
        verdict, red = grade(rows, "A00")
        if score is None or score[0] != score[1]:
            emit("REFUSED: the real page is not green at %dx%d (score=%r red=%r)." % (w, h, score, red))
            emit(out[-1500:])
            return 3
        baseline[(w, h)] = score
        emit("baseline: real page %dx%d -> %s/%s" % (w, h, score[0], score[1]))
    emit()

    built = {}
    for stale in os.listdir("tests"):
        if stale.startswith("_c"):
            shutil.rmtree(os.path.join("tests", stale))
    for cid, why, w, h, fname, needle, repl, want in CONTROLS:
        d = os.path.join("tests", "_" + cid)
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d)
        texts = dict(sources)
        texts[fname] = texts[fname].replace(needle, repl, 1)
        for name in FILES:
            for a, b in COPY_REWRITES:
                texts[name] = texts[name].replace(a, b)
            with io.open(os.path.join(d, name), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(texts[name])
        built[cid] = d
    emit("built %d control copies under tests/_cNN/ (path rewrite only, plus one patch each)"
         % len(CONTROLS))
    emit()

    # c0 identity arm: an unmutated copy has to be green, otherwise a red in a
    # mutant may be the copy rather than the defect.
    d0 = os.path.join("tests", "_c0")
    if os.path.isdir(d0):
        shutil.rmtree(d0)
    os.makedirs(d0)
    for name in FILES:
        text = sources[name]
        for a, b in COPY_REWRITES:
            text = text.replace(a, b)
        with io.open(os.path.join(d0, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    identity_failed = False
    for w, h in ((1440, 900), (390, 844)):
        out, rows, score = run_verify(w, h, "./_c0/index.html")
        _, red = grade(rows, "A00")
        emit("identity arm c0 @ %dx%d -> %s  red=%s"
             % (w, h, "%s/%s" % score if score else "none", ",".join(red) or "none"))
        if not score or score[0] != score[1]:
            identity_failed = True
    if identity_failed:
        emit("REFUSED: the unmutated copy is not green, so no red below is attributable to its defect.")
        return 4
    emit()

    killed = 0
    for cid, why, w, h, fname, needle, repl, want in CONTROLS:
        out, rows, score = run_verify(w, h, "./_%s/index.html" % cid)
        verdict, red = grade(rows, want)
        if verdict == "INVALID":
            emit("%s  INVALID  %s" % (cid, "; ".join(red)))
            emit(out[-1200:])
            return 5
        if verdict == "KILLED":
            killed += 1
        extras = [r for r in red if r != want]
        emit("%s  %-8s %s @ %dx%d -> %s expected %s red, got %s%s"
             % (cid, verdict, want, w, h, "%s/%s" % score if score else "none", want,
                ",".join(red) or "none",
                "" if not extras else "   (also red: %s)" % ",".join(extras)))
        emit("      defect: %s" % why)

    emit()
    emit("killed %d/%d controls" % (killed, len(CONTROLS)))
    emit("control copies are build output and are not committed (see .gitignore)")

    ok, size, digest = append_log(lines)
    if not ok:
        emit("REFUSED: the append changed bytes below the published prefix of %s." % LOG)
        return 6
    emit("log: %s appended (%d bytes, sha256 %s)" % (LOG, size, digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
