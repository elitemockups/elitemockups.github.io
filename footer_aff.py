#!/usr/bin/env python3
"""Adds «Affiliate Program» to the footer of the home and the pages. Run from gumroad-kit on the Mac.
  python3 footer_aff.py          checks only
  python3 footer_aff.py --go     publishes; originals go to undo-affiliates/<date>/
Each page is pulled again right before the push; it stops if anybody edited it. Safe to run again."""
import html, json, os, re, sys, time
os.environ["PATH"] = os.path.expanduser("~/.local/bin") + ":" + os.environ["PATH"]
GO = "--go" in sys.argv; sys.argv = sys.argv[:1]
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
W = "https://www.elitemockups.com/"
def add(s):
    if W + 'affiliate-program"' in s: return s
    i = s.rfind("<footer"); m = re.compile(r'<li><a href="%shelp"[^>]*>[^<]*</a></li>' % re.escape(W)).search(s, i)
    if i < 0 or not m: raise SystemExit("STOPPED: footer not found")
    return s[:m.end()] + '\n<li><a href="%saffiliate-program">Affiliate Program</a></li>' % W + s[m.end():]
sq = lambda t: re.sub(r'\s|"', "", re.sub(r"\s*/?>\s*(</(path|circle|rect|line|polyline|polygon|ellipse)>)?", ">", html.unescape(t).replace("viewBox", "viewbox")))
PAGES = "about advertising-mockups apparel-mockups branding-mockups device-mockups editorial-mockups free-mockups help merchandise-mockups mockup-bundles motion-templates packaging-mockups poster-frame-mockups signage-mockups stock-photography".split()
if __name__ == "__main__":
    from downloads import gum
    U = os.path.join(H, "undo-affiliates", time.strftime("%Y-%m-%d-%H%M%S")); os.makedirs(U)
    def pull(ref, n): f = os.path.join(U, n); gum("pages", "pull", ref, "-o", f, "--force"); return open(f, encoding="utf-8").read()
    todo = []
    for ref in PAGES + ["profile"]:
        old = pull(ref, ref + ".html"); new = add(old)
        if old == new: print("up to date", ref); continue
        f = os.path.join(U, ref + ".new.html"); open(f, "w", encoding="utf-8").write(new)
        r = gum("pages", "preview", f).get("sanitization_report") or {}
        if r.get("truncated") or r.get("removed_attributes") or [t for t in r.get("removed_tags") or [] if t["tag"] not in ("meta", "title")]: sys.exit("STOPPED sanitizer " + ref + json.dumps(r)[:400])
        todo.append((ref, old, new, f)); print("ready", ref, len(new), flush=True)
    for ref, old, new, f in todo if GO else []:
        if pull(ref, ref + ".now.html") != old: sys.exit("STOPPED %s was edited meanwhile, run again" % ref)
        gum("pages", "push", ref, f, "--yes")
        if sq(pull(ref, ref + ".after.html")) != sq(new): sys.exit("STOPPED %s differs, see %s" % (ref, U))
        print("published", ref, flush=True)
    print("END", "published" if GO else "checked", U)
