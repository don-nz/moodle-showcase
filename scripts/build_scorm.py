#!/usr/bin/env python3
"""Package the showcase quizzes as SCORM 1.2 zips, one per quiz.

    python3 scripts/build_scorm.py [ID ...] [--out DIR] [--pass PERCENT]

Each zip holds the quiz's built page from content/built/ (as index.html) and an
imsmanifest.xml. Upload a zip to Moodle as a SCORM package activity: each one gets
its own gradebook column. With no IDs, every quiz in content/manifest.json is packaged.

A small script is added to each page. It finds the LMS's SCORM 1.2 API and:
  - graded quizzes: when the summary shows, sends the score as a percentage
    (cmi.core.score.raw, min 0, max 100) and "passed" or "failed" against --pass
    (default 50). Restarting the quiz and finishing again sends the new score.
  - simulators (graded: false): marks the activity "completed" when opened.
Like the LTI score script, it wraps the quiz engine's showSummary/resetQuiz and
never changes the quiz itself. Opened outside an LMS, the page works as normal.

Unlike LTI, a SCORM zip hands the files to whoever holds it.
Default output is dist/scorm/ (git-ignored): the zips are rebuilt from content/built/
whenever needed, so they are not committed.
"""
import argparse
import json
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "content" / "manifest.json"
BUILT = ROOT / "content" / "built"

# Hides the "back to the site" link, as the LTI tool does: inside an LMS there is no site to go back to.
LMS_STYLE = ("<style>.back-link { display: none !important; } "
             ".card-top-bar { justify-content: flex-end; }</style>\n")

SCORM_SCRIPT = """
<script>
(function () {
  var GRADED = __GRADED__, PASS = __PASS__;
  function findAPI(w) {
    for (var i = 0; w && i < 10; i++) {
      try { if (w.API) return w.API; } catch (e) { return null; }
      if (w.parent === w) break;
      w = w.parent;
    }
    return null;
  }
  var api = findAPI(window) || (window.opener ? findAPI(window.opener) : null);
  if (!api) { console.info('SCORM: no LMS found; the quiz works but scores are not recorded.'); return; }
  var started = new Date(), finished = false, box = null;
  api.LMSInitialize('');
  function set(k, v) { return api.LMSSetValue(k, String(v)); }
  function sessionTime() {
    var s = Math.round((new Date() - started) / 1000), h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60);
    s = s % 60;
    return (h < 10 ? '000' : h < 100 ? '00' : h < 1000 ? '0' : '') + h + ':' + (m < 10 ? '0' : '') + m + ':' + (s < 10 ? '0' : '') + s;
  }
  function finish() {
    if (finished) return;
    finished = true;
    set('cmi.core.session_time', sessionTime());
    set('cmi.core.exit', '');
    api.LMSCommit('');
    api.LMSFinish('');
  }
  window.addEventListener('pagehide', finish);
  window.addEventListener('beforeunload', finish);

  var status = api.LMSGetValue('cmi.core.lesson_status');
  if (!GRADED) { set('cmi.core.lesson_status', 'completed'); api.LMSCommit(''); return; }
  if (status === 'not attempted' || status === '') { set('cmi.core.lesson_status', 'incomplete'); api.LMSCommit(''); }
  if (typeof showSummary !== 'function') return;

  function banner(text, ok) {
    if (!box) {
      box = document.createElement('div');
      box.setAttribute('role', 'status');
      box.style.cssText = 'position:fixed;left:50%;bottom:16px;transform:translateX(-50%);z-index:9999;' +
        'max-width:min(92vw,560px);padding:10px 16px;border-radius:8px;font:600 15px/1.4 system-ui,sans-serif;' +
        'box-shadow:0 4px 16px rgba(0,0,0,.25);color:#fff';
      document.body.appendChild(box);
    }
    box.style.background = ok ? '#1d7a46' : '#b3261e';
    box.textContent = text;
  }
  var sent = false;
  function report() {
    if (sent) return;
    sent = true;
    var total = QUESTIONS.length, right = 0;
    for (var i = 0; i < total; i++) if (isAnswerCorrect(QUESTIONS[i], Q[i])) right++;
    var pct = total ? Math.round(100 * right / total) : 0;
    set('cmi.core.score.min', 0);
    set('cmi.core.score.max', 100);
    set('cmi.core.score.raw', pct);
    set('cmi.core.lesson_status', pct >= PASS ? 'passed' : 'failed');
    var c = api.LMSCommit(''), ok = c === 'true' || c === true;
    banner(ok ? 'Score saved: ' + right + ' / ' + total + ' (' + pct + '%)'
              : 'Your score could not be saved (' + right + ' / ' + total + ').', ok);
  }
  var origSummary = showSummary, origReset = resetQuiz;
  window.showSummary = function () {
    var r = origSummary.apply(this, arguments);
    try { report(); } catch (e) { console.error(e); }
    return r;
  };
  window.resetQuiz = function () {
    sent = false;
    if (box) { box.remove(); box = null; }
    return origReset.apply(this, arguments);
  };
})();
</script>
"""

IMSMANIFEST = """<?xml version="1.0" encoding="UTF-8"?>
<manifest identifier="{ident}" version="1.0"
  xmlns="http://www.imsproject.org/xsd/imscp_rootv1p1p2"
  xmlns:adlcp="http://www.adlnet.org/xsd/adlcp_rootv1p2"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://www.imsproject.org/xsd/imscp_rootv1p1p2 imscp_rootv1p1p2.xsd
                      http://www.imsglobal.org/xsd/imsmd_rootv1p2p1 imsmd_rootv1p2p1.xsd
                      http://www.adlnet.org/xsd/adlcp_rootv1p2 adlcp_rootv1p2.xsd">
  <metadata>
    <schema>ADL SCORM</schema>
    <schemaversion>1.2</schemaversion>
  </metadata>
  <organizations default="org">
    <organization identifier="org">
      <title>{title}</title>
      <item identifier="item" identifierref="res" isvisible="true">
        <title>{title}</title>{mastery}
      </item>
    </organization>
  </organizations>
  <resources>
    <resource identifier="res" type="webcontent" adlcp:scormtype="sco" href="index.html">
      <file href="index.html"/>
    </resource>
  </resources>
</manifest>
"""


def package(quiz: dict, out_dir: Path, pass_pct: int) -> Path:
    page = (BUILT / f"{quiz['id']}.html").read_text(encoding="utf-8")
    graded = bool(quiz.get("graded", True))
    script = SCORM_SCRIPT.replace("__GRADED__", json.dumps(graded)).replace("__PASS__", str(pass_pct))
    cut = page.lower().rfind("</body>")
    page = page[:cut] + script + page[cut:] if cut >= 0 else page + script
    cut = page.lower().find("</head>")
    if cut >= 0:
        page = page[:cut] + LMS_STYLE + page[cut:]
    mastery = f"\n        <adlcp:masteryscore>{pass_pct}</adlcp:masteryscore>" if graded else ""
    manifest = IMSMANIFEST.format(ident=escape(f"aht-{quiz['id']}"), title=escape(quiz["title"]), mastery=mastery)
    out = out_dir / f"{quiz['id']}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("imsmanifest.xml", manifest)
        z.writestr("index.html", page)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*", help="quiz ids from content/manifest.json (default: all)")
    ap.add_argument("--out", default=str(ROOT / "dist" / "scorm"))
    ap.add_argument("--pass", dest="pass_pct", type=int, default=50, help="pass mark in percent (default 50)")
    args = ap.parse_args()
    quizzes = {q["id"]: q for q in json.loads(MANIFEST.read_text())["quizzes"]}
    unknown = [i for i in args.ids if i not in quizzes]
    if unknown:
        print(f"Unknown quiz id(s): {', '.join(unknown)}", file=sys.stderr)
        return 2
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    for qid in args.ids or quizzes:
        out = package(quizzes[qid], out_dir, args.pass_pct)
        print(f"{qid}: {out} ({out.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
