"""
ps_run: run one ExtendScript (JSX) job inside a live Adobe Photoshop on macOS and return one
machine-readable result. The shared entry point for every scenario-photoshop-* skill.

Why ExtendScript through AppleScript: it needs no plugin install, answers as soon as Photoshop
runs, reaches the whole Action Manager (executeAction takes the same descriptors that UXP batchPlay
sends), and keeps the skills independent of any third-party bridge. UXP-only features (the imaging
API, executeAsModal, secure storage) are out of its reach.

Shell:
  python3 ps_run.py job.jsx [--undo "Scenario: name"] [--timeout 120] [--json out.json]
                    [--doc NAME]   # refuse the job unless this document is the active one
  python3 ps_run.py -e "return app.documents.length"
  python3 ps_run.py --find       # Photoshop app path, AppleScript name and version (exit 5 if none)
  python3 ps_run.py --launch     # start Photoshop without stealing focus, wait until it answers
  python3 ps_run.py --ping       # {"ok": true, "result": {"version": ..., "documents": n}}

Job protocol:
  A job is the BODY of a JavaScript function. It may `return` any JSON-able value. Ruler and type
  units are set to pixels and points for the job and restored after; dialogs are suppressed
  (DialogModes.NO) and restored. With undo="Scenario: name" and an open document, the job runs
  inside app.activeDocument.suspendHistory, so all its edits are ONE history state (one Ctrl+Z).
  Helpers defined before the body (the prelude):
    psr_log(msg)                         adds a line to result["log"]
    psr_new_doc(w, h, name, opts)        new document the job owns; opts: {mode: "rgb"|"gray"|
                                         "cmyk"|"lab", bits: 8|16|32, fill: "white"|"transparent",
                                         ppi: 72}
    psr_dup(doc, name, merged)           duplicate the job owns (merged=true flattens the copy)
    psr_open(path)                       open a file as a document the job owns; refuses a file
                                         that is already open (app.open would return the user's
                                         own document, and the job would then close it)
    psr_close(doc)                       close WITHOUT saving, only a document this job created
    psr_export(doc, path, fmt, opts)     save a COPY as png|jpg|tif|psd|tga, creating the folder.
                                         Refuses the file of any open document, and an existing
                                         file these scripts did not write (opts.overwrite: true
                                         lifts the second, when the user asked for it). tga with
                                         opts.alpha writes 32-bit with the alpha channel
    psr_owned(doc)                       true when this job created or opened the document
    psr_hold_selection(doc)              store the active selection and drop it, so filters and new
                                         adjustment layers act on the whole layer; returns a token
    psr_return_selection(doc, token)     bring it back
    __json(value)                        JSON text of a value (UnitValue becomes a number of px)
  The result dict: {"ok", "result", "error", "line", "log", "ms", "exit"}.
  A job that opened or created documents gives the front back to the document it started on,
  unless it leaves one of its own in front.

From Python: run(body, undo=...) returns the dict and never raises on a Photoshop error, so read
"ok". job(body, undo=...) returns the value and raises instead.

The document: every job edits app.activeDocument, and the user can click another tab between two
jobs. pin("poster.psd") makes every later run() in this process, toolkit calls included, refuse
unless that document is active; pin(None) lifts it. new_canvas and build_stack, which leave a new
document in front, move the pin to it. run(..., doc=) checks one job.

Guards (a lint over the job body, not a sandbox: it catches the common forms only). Refused: .save(,
.saveAs(, .close(, exportDocument(, app.quit, app.purge, runMenuItem, $.evalFile, a literal "save",
"close" or "quit" event, and flatten or mergeVisibleLayers on app.activeDocument itself. Use
psr_export, psr_open and psr_close. allow_unsafe=True lifts the lint for a test you wrote yourself;
never use it on the user's documents.

Exit codes: 0 ok, 1 job raised, 2 usage or lint refusal, 3 Photoshop not running or not answering,
4 timeout (a modal dialog is often open in Photoshop), 5 Photoshop not found, 6 macOS refused
automation (System Settings > Privacy & Security > Automation: allow your terminal to control
Adobe Photoshop).
"""

import contextlib
import glob
import json
import os
import plistlib
import re
import subprocess
import sys
import tempfile
import time

RESULT_TAG = "PS_RESULT "

PRELUDE = r"""
var __psr_log = [];
var __psr_created = [];
var __psr_wrote = [], __psr_stamps = [];
function psr_log(m) { __psr_log.push(String(m)); }
function __json(v) {
  // ExtendScript's regex engine rejects \u escapes in character classes: escape by code point.
  function esc(s) {
    s = String(s);
    var out = '"';
    for (var i = 0; i < s.length; i++) {
      var c = s.charAt(i), n = s.charCodeAt(i);
      if (c === '"') out += '\\"';
      else if (c === "\\") out += "\\\\";
      else if (c === "\n") out += "\\n";
      else if (c === "\r") out += "\\r";
      else if (c === "\t") out += "\\t";
      else if (n < 32 || (n >= 127 && n < 160) || n === 8232 || n === 8233)
        out += "\\u" + ("0000" + n.toString(16)).slice(-4);
      else out += c;
    }
    return out + '"';
  }
  function enc(x, depth) {
    if (depth > 40) return '"<depth>"';
    // UnitValue first: a zero UnitValue compares equal to null in ExtendScript.
    if (typeof UnitValue !== "undefined" && x instanceof UnitValue) {
      try { return String(Number(x.as("px"))); } catch (e) { return esc(x.toString()); }
    }
    if (x === null || x === undefined) return "null";
    if (typeof x === "number") return isFinite(x) ? String(x) : "null";
    if (typeof x === "boolean") return x ? "true" : "false";
    if (typeof x === "string") return esc(x);
    if (x instanceof Array) {
      var a = [];
      for (var i = 0; i < x.length; i++) a.push(enc(x[i], depth + 1));
      return "[" + a.join(",") + "]";
    }
    if (typeof x === "object") {
      var o = [];
      for (var k in x) {
        if (x.hasOwnProperty && !x.hasOwnProperty(k)) continue;
        if (typeof x[k] === "function") continue;
        o.push(esc(k) + ":" + enc(x[k], depth + 1));
      }
      return "{" + o.join(",") + "}";
    }
    return esc(String(x));
  }
  return enc(v, 0);
}
function psr_owned(doc) {
  for (var i = 0; i < __psr_created.length; i++) if (__psr_created[i] === doc.id) return true;
  return false;
}
function psr_new_doc(w, h, name, opts) {
  opts = opts || {};
  var modes = {rgb: NewDocumentMode.RGB, gray: NewDocumentMode.GRAYSCALE,
               cmyk: NewDocumentMode.CMYK, lab: NewDocumentMode.LAB};
  var bits = {8: BitsPerChannelType.EIGHT, 16: BitsPerChannelType.SIXTEEN,
              32: BitsPerChannelType.THIRTYTWO};
  var fill = opts.fill === "transparent" ? DocumentFill.TRANSPARENT : DocumentFill.WHITE;
  var d = app.documents.add(UnitValue(w, "px"), UnitValue(h, "px"), opts.ppi || 72,
                            name || "psr_temp", modes[opts.mode || "rgb"], fill, 1,
                            bits[opts.bits || 8]);
  __psr_created.push(d.id);
  return d;
}
function psr_dup(doc, name, merged) {
  var d = doc.duplicate(name || (doc.name + " copy"), merged === true);
  __psr_created.push(d.id);
  return d;
}
// Case folded only to refuse more: two names that differ by case can be two files, so ownership in
// psr_export compares fsName as it is.
function psr_path(f) { return String(f.fsName).toLowerCase(); }
// The open document backed by file f, or null. An unsaved document has no fullName and throws.
function psr_doc_of(f) {
  for (var i = 0; i < app.documents.length; i++) {
    var p = null;
    try { p = psr_path(app.documents[i].fullName); } catch (e) {}
    if (p !== null && p === psr_path(f)) return app.documents[i];
  }
  return null;
}
function psr_open(path) {
  var f = new File(path), ids = {};
  if (!f.exists) throw new Error("file not found: " + path);
  if (psr_doc_of(f)) throw new Error("psr_open refused: already open in Photoshop: " + f.fsName);
  for (var i = 0; i < app.documents.length; i++) ids[app.documents[i].id] = true;
  var d = app.open(f);
  if (ids[d.id]) throw new Error("psr_open refused: Photoshop returned a document that was already open: " + d.name);
  __psr_created.push(d.id);
  return d;
}
function psr_hold_selection(doc) {
  try { doc.selection.bounds; } catch (e) { return null; }
  var ch = doc.channels.add(); ch.name = "psr_held_selection";
  doc.selection.store(ch);
  doc.activeChannels = doc.componentChannels;
  doc.selection.deselect();
  return ch;
}
function psr_return_selection(doc, ch) {
  if (!ch) return;
  // A selection with no pixel above 50% cannot be loaded back.
  try { doc.selection.load(ch, SelectionType.REPLACE); } catch (e) { psr_log("selection not restored: " + e); }
  ch.remove();
  try { doc.activeChannels = doc.componentChannels; } catch (e2) {}
}
function psr_close(doc) {
  if (!psr_owned(doc)) throw new Error("psr_close refused: document '" + doc.name +
                                       "' was not created by this job");
  doc.close(SaveOptions.DONOTSAVECHANGES);
}
function psr_export(doc, path, fmt, opts) {
  opts = opts || {};
  var f = new File(path), ours = false;
  // doc is usually an unsaved duplicate, so its own path says nothing: check every open document.
  var holder = psr_doc_of(f);
  if (holder) throw new Error("psr_export refused: target is the file of the open document '" + holder.name + "'");
  if (f.exists && opts.overwrite !== true) {
    for (var i = 0; i < __psr_wrote.length; i++) if (new File(__psr_wrote[i]).fsName === f.fsName) ours = true;
    for (var j = 0; j < __psr_ours.length; j++) if (new File(__psr_ours[j]).fsName === f.fsName) ours = true;
    if (!ours) throw new Error("psr_export refused: the file exists and these scripts did not write it, " +
                               "choose another path: " + f.fsName);
  }
  // A missing folder fails as "General Photoshop error ... not available in this version".
  if (!f.parent.exists && !f.parent.create()) throw new Error("psr_export: cannot create folder " + f.parent.fsName);
  var so;
  fmt = String(fmt || "png").toLowerCase();
  if (fmt === "png") { so = new PNGSaveOptions(); so.compression = opts.compression || 6; }
  else if (fmt === "jpg" || fmt === "jpeg") { so = new JPEGSaveOptions(); so.quality = opts.quality === undefined ? 10 : opts.quality; }
  else if (fmt === "tif" || fmt === "tiff") { so = new TiffSaveOptions(); so.layers = opts.layers === true; }
  else if (fmt === "psd") { so = new PhotoshopSaveOptions(); so.layers = true; }
  else if (fmt === "tga") {
    // PNG keeps transparency, not alpha channels; a packed texture's 4th channel needs TGA.
    so = new TargaSaveOptions(); so.alphaChannels = opts.alpha === true; so.rleCompression = false;
    if (opts.alpha === true) so.resolution = TargaBitsPerPixels.THIRTYTWO;
    else so.resolution = TargaBitsPerPixels.TWENTYFOUR;
  }
  else throw new Error("psr_export: unknown format " + fmt);
  doc.saveAs(f, so, true, Extension.LOWERCASE);
  var w = new File(f.fsName);
  __psr_wrote.push(f.fsName);
  __psr_stamps.push([w.length || 0, w.modified ? w.modified.getTime() : null]);
  return f.fsName;
}
"""

WRAPPER = r"""
var __psr_ours = %OURS%;
var __psr_res = null, __psr_err = null, __psr_line = null;
function __psr_main() {
  try { __psr_res = (function () {
%BODY%
  })(); } catch (e) { __psr_err = String(e); __psr_line = e.line || null; }
}
(function () {
  var t0 = new Date().getTime();
  var src = app.documents.length > 0 ? app.activeDocument : null, want = %DOC%;
  var had = src !== null;  // src itself throws "Object is invalid" once the job closes that document
  var ru = app.preferences.rulerUnits, tu = app.preferences.typeUnits, dm = app.displayDialogs;
  app.preferences.rulerUnits = Units.PIXELS;
  app.preferences.typeUnits = TypeUnits.POINTS;
  app.displayDialogs = DialogModes.NO;
  try {
    var undo = %UNDO%;
    if (want !== null && (src === null || (typeof want === "number" ? src.id : src.name) !== want))
      throw new Error("wrong document: the active one is " + (src ? "'" + src.name + "'" : "none") + ", expected " + want);
    if (undo && app.documents.length > 0) app.activeDocument.suspendHistory(undo, "__psr_main()");
    else __psr_main();
  } catch (e) { if (!__psr_err) { __psr_err = String(e); __psr_line = e.line || null; } }
  if (__psr_err !== null) {
    // A failed job closes the temp documents it created, so no copy is left in front of the user.
    for (var i = app.documents.length - 1; i >= 0; i--) {
      try { var d = app.documents[i];
            for (var k = 0; k < __psr_created.length; k++)
              if (__psr_created[k] === d.id) { d.close(SaveOptions.DONOTSAVECHANGES); __psr_log.push("closed temp " + d.name); break; } }
      catch (e2) {}
    }
  }
  // Closing a temp document leaves the front to whichever tab Photoshop picks.
  if (had && __psr_created.length > 0) {
    try { if (__psr_err !== null || !psr_owned(app.activeDocument)) app.activeDocument = src; } catch (e3) {}
  }
  app.preferences.rulerUnits = ru;
  app.preferences.typeUnits = tu;
  app.displayDialogs = dm;
  return "%TAG%" + __json({ok: __psr_err === null, result: __psr_res, error: __psr_err,
                           line: __psr_line, log: __psr_log, wrote: __psr_wrote, stamps: __psr_stamps, ms: new Date().getTime() - t0});
})();
"""

UNSAFE = [
    (r"\.\s*save\s*\(", "calls .save()"),
    (r"\.\s*saveAs\s*\(", "calls .saveAs() (use psr_export)"),
    (r"\.\s*close\s*\(", "calls .close() (use psr_close on a document the job created)"),
    (r"app\s*\.\s*quit", "quits Photoshop"),
    # The event name as the only argument of any call, since jobs alias charIDToTypeID.
    (r"(?<!getByName)\(\s*['\"](save|Sv  |close|Cls |quit)['\"]\s*\)",
     "sends a save, close or quit Action Manager event"),
    (r"\.\s*exportDocument\s*\(", "calls .exportDocument() (use psr_export)"),
    (r"app\s*\.\s*activeDocument\s*\.\s*(flatten|mergeVisibleLayers)\s*\(",
     "flattens the user's document (work on psr_dup)"),
    (r"app\s*\.\s*purge\s*\(", "purges History or the clipboard"),
    (r"runMenuItem", "runs a menu command"),
    (r"\$\s*\.\s*evalFile", "runs a file the lint cannot see"),
    (r"new\s+(File|Folder)\s*\([^)]*\)\s*\.\s*(remove|rename)\s*\(", "deletes or renames a file"),
]


def lint(body):
    """Return the list of guard violations in a job body (empty list = allowed)."""
    return [why for pat, why in UNSAFE if re.search(pat, body)]


def find_photoshop():
    """The running Photoshop, else the newest installed one: {"path", "name", "version"} or None."""
    found = []
    for app in glob.glob("/Applications/Adobe Photoshop*/Adobe Photoshop*.app"):
        try:
            with open(os.path.join(app, "Contents", "Info.plist"), "rb") as f:
                info = plistlib.load(f)
        except OSError:
            continue
        ver = info.get("CFBundleShortVersionString", "0")
        key = tuple(int(x) for x in re.findall(r"\d+", ver)[:3])
        found.append((key, {"path": app, "name": os.path.basename(app)[:-4], "version": ver}))
    if len(found) > 1:
        found = [f for f in found if is_running(f[1])] or found
    return max(found, key=lambda f: f[0])[1] if found else None


def is_running(ps=None):
    ps = ps or find_photoshop()
    if not ps:
        return False
    # pgrep takes a pattern: "Adobe Photoshop (Beta)" unescaped never matches itself.
    exe = re.sub(r"([][().*+?{}|^$\\])", r"\\\1", os.path.join(ps["path"], "Contents", "MacOS"))
    out = subprocess.run(["pgrep", "-f", exe], capture_output=True, text=True)
    return out.returncode == 0


def _osascript(script, timeout):
    try:
        p = subprocess.run(["osascript", "-e", script], capture_output=True, text=True,
                           timeout=timeout + 15)
    except subprocess.TimeoutExpired:
        return None, "timeout", 4
    err = p.stderr.strip()
    if p.returncode != 0:
        if "-1743" in err or "Not authorized" in err:
            return None, err, 6
        if "-1712" in err or "timed out" in err:
            return None, err, 4
        # -609: the connection broke, so Photoshop quit or crashed while the job ran.
        if "-600" in err or "-609" in err or "isn’t running" in err or "isn't running" in err:
            return None, err, 3
        return None, err, 1
    return p.stdout.rstrip("\n"), err, 0


def build(body, undo=None, doc=None, ours=()):
    """The full JSX text for a job body (prelude + wrapper). `doc`: the name or id the active
    document must have. `ours`: files psr_export may write over."""
    return (PRELUDE + WRAPPER.replace("%UNDO%", json.dumps(undo or None)).replace("%TAG%", RESULT_TAG)
            .replace("%DOC%", json.dumps(doc)).replace("%OURS%", json.dumps(list(ours)))
            .replace("%BODY%", body))


ANY_DOC = object()     # run(..., doc=ANY_DOC) ignores the pin
_pinned = [None]


@contextlib.contextmanager
def pinned(doc):
    """pin(doc) for the length of a with block."""
    before = _pinned[0]
    _pinned[0] = doc
    try:
        yield
    finally:
        _pinned[0] = before


def pin(doc):
    """Every later run() in this process refuses unless `doc` (name or id) is the active document."""
    _pinned[0] = doc


def follow(doc):
    """A toolkit call left a new document in front: move an active pin to it (no pin: nothing)."""
    if _pinned[0] is not None:
        _pinned[0] = doc


# Files psr_export wrote, with their size and time: a file changed since then is no longer ours.
def _ledger_path():
    return os.path.join(tempfile.gettempdir(), "scenario-ps-run", "written.json")


def _stamp(path):
    try:
        st = os.stat(path)
    except OSError:
        return None
    return [st.st_size, st.st_mtime_ns]


def _ours():
    """{path: stamp} of the files these scripts wrote that nobody changed since."""
    try:
        with open(_ledger_path(), encoding="utf-8") as f:
            known = json.load(f)
        return {p: st for p, st in known.items() if _stamp(p) == st}
    except (OSError, ValueError, AttributeError):
        return {}


def _record(paths, exported=()):
    """Add files to the ledger. `exported`: their [size, modified ms] as the job left them. A file
    that differs by now was changed by someone else while the job ran, so it is not ours."""
    known, at_export = _ours(), dict(zip(paths, exported))
    for p in paths:
        st, at = _stamp(p), at_export.get(p)
        # ExtendScript rounds the modification time to the second.
        if not st or (at and at[1] is not None and (st[0] != at[0] or abs(st[1] / 1e6 - at[1]) >= 1000)):
            known.pop(p, None)
        else:
            known[p] = st
    os.makedirs(os.path.dirname(_ledger_path()), exist_ok=True)
    tmp = "%s.%d" % (_ledger_path(), os.getpid())
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(known, f)
    os.replace(tmp, _ledger_path())


def claim(path):
    """The absolute path of a file Python is about to write itself. Raises when it exists and these
    scripts did not write it. Call _record([path]) after writing."""
    path = os.path.abspath(path)
    if os.path.exists(path) and path not in _ours():
        raise RuntimeError("refused: the file exists and these scripts did not write it, choose "
                           "another path: %s" % path)
    return path


_counter = [0]


def run(body, undo=None, timeout=120, allow_unsafe=False, ps=None, launch=False, doc=None):
    """Run a job body in the live Photoshop. Returns the result dict (see module docstring)."""
    t0 = time.time()
    ps = ps or find_photoshop()
    if not ps:
        return {"ok": False, "error": "Photoshop not found in /Applications", "exit": 5}
    if not allow_unsafe:
        bad = lint(body)
        if bad:
            return {"ok": False, "error": "guard refused the job: " + "; ".join(bad), "exit": 2}
    if not is_running(ps):
        if not launch:
            return {"ok": False, "error": "Photoshop is not running (ps_run.py --launch)",
                    "exit": 3}
        launched = launch_photoshop(ps)
        if not launched.get("ok"):
            return launched
    tmpdir = os.path.join(tempfile.gettempdir(), "scenario-ps-run")
    os.makedirs(tmpdir, exist_ok=True)
    _counter[0] += 1
    path = os.path.join(tmpdir, "job_%d_%d.jsx" % (os.getpid(), _counter[0]))
    with open(path, "w", encoding="utf-8") as f:
        want = _pinned[0] if doc is None else None if doc is ANY_DOC else doc
        f.write(build(body, undo, want, _ours()))
    # Photoshop 2026 (27.11, measured) fails with error 8800 when `do javascript` is given a file
    # alias, while the same file runs through $.evalFile from an inline call. Inline it is.
    js = "$.evalFile(new File(%s))" % json.dumps(path)
    script = ('with timeout of %d seconds\n tell application "%s" to do javascript %s\n'
              'end timeout' % (timeout, ps["name"], json.dumps(js)))
    out, err, code = _osascript(script, timeout)
    ms = int((time.time() - t0) * 1000)
    if code != 0:
        hints = {3: "Photoshop quit or crashed during the job: its open documents may be lost or "
                 "reopened as unsaved \"-Recovered\" copies" if "-609" in err else
                 "Photoshop is not answering", 4: "timed out; a modal dialog may be open "
                 "in Photoshop", 6: "macOS refused automation: allow the terminal to control "
                 "Photoshop in System Settings > Privacy & Security > Automation"}
        return {"ok": False, "error": hints.get(code, "osascript failed") + ": " + err[-400:],
                "exit": code, "ms": ms, "jsx": path}
    tagged = out[out.find(RESULT_TAG):] if RESULT_TAG in out else None
    if not tagged:
        return {"ok": False, "error": "no result line from Photoshop: " + out[-400:], "exit": 1,
                "ms": ms, "jsx": path}
    res = json.loads(tagged[len(RESULT_TAG):])
    res["exit"] = 0 if res.get("ok") else 1
    if res.get("wrote"):
        _record(res["wrote"], res.pop("stamps", None) or ())
    offset = (PRELUDE + WRAPPER.split("%BODY%")[0]).count("\n")
    if isinstance(res.get("line"), int) and res["line"] > offset:
        res["body_line"] = res["line"] - offset
    res["ms_total"] = ms
    if not res.get("ok"):
        res["jsx"] = path
    return res


def job(body, undo=None, **kw):
    """run(), returning the job's value and raising RuntimeError when it fails."""
    res = run(body, undo=undo, **kw)
    if not res.get("ok"):
        raise RuntimeError("%s (line %s)" % (res.get("error"), res.get("body_line", res.get("line"))))
    return res["result"]


def run_file(path, **kw):
    with open(path, encoding="utf-8") as f:
        return run(f.read(), **kw)


def launch_photoshop(ps=None, wait=240):
    """Start Photoshop in the background (no focus steal) and wait until it answers a ping."""
    ps = ps or find_photoshop()
    if not ps:
        return {"ok": False, "error": "Photoshop not found", "exit": 5}
    if not is_running(ps):
        subprocess.run(["open", "-g", "-a", ps["path"]], check=False)
    t_end = time.time() + wait
    last = None
    while time.time() < t_end:
        time.sleep(3)
        if not is_running(ps):
            continue
        last = run("return {version: app.version};", ps=ps, timeout=20, doc=ANY_DOC)
        if last.get("ok"):
            return {"ok": True, "result": last["result"], "exit": 0}
        if last.get("exit") == 6:
            return last
    return {"ok": False, "error": "Photoshop did not answer within %ds: %s" %
            (wait, (last or {}).get("error")), "exit": 3}


PING = ("var docs = [];\nfor (var i = 0; i < app.documents.length; i++) "
        "docs.push(app.documents[i].name);\n"
        "return {version: app.version, documents: app.documents.length, names: docs,\n"
        "        active: app.documents.length ? app.activeDocument.name : null};")


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description="Run a JSX job in the live Photoshop (macOS).")
    ap.add_argument("job", nargs="?", help="file with a job body")
    ap.add_argument("-e", dest="code", help="job body given inline")
    ap.add_argument("--undo", help="history state name (one undo step)")
    ap.add_argument("--doc", help="refuse unless this document is the active one")
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--json", dest="json_out", help="also write the result JSON here")
    ap.add_argument("--allow-unsafe", action="store_true", help="lift the save/close lint")
    ap.add_argument("--find", action="store_true")
    ap.add_argument("--launch", action="store_true")
    ap.add_argument("--ping", action="store_true")
    a = ap.parse_args(argv)
    if a.json_out:
        a.json_out = claim(a.json_out)      # before the job runs, so a refusal loses nothing
    if a.find:
        ps = find_photoshop()
        print(json.dumps(ps or {"error": "not found"}))
        return 0 if ps else 5
    if a.launch:
        res = launch_photoshop()
    elif a.ping:
        res = run(PING, timeout=a.timeout, doc=ANY_DOC)
    elif a.code or a.job:
        opts = {"undo": a.undo, "doc": a.doc, "timeout": a.timeout, "allow_unsafe": a.allow_unsafe}
        res = run(a.code, **opts) if a.code else run_file(a.job, **opts)
    else:
        ap.print_usage()
        return 2
    if a.json_out:
        with open(a.json_out, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2)
        _record([a.json_out])
    print(RESULT_TAG + json.dumps(res))
    return res.get("exit", 1)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
