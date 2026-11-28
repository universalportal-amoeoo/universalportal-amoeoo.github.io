#!/usr/bin/env python3
"""Local HTML link check: every href/src that is site-absolute must resolve to a file; folder links must end in '/'; flag banned strings."""
import re, sys
from pathlib import Path
from html.parser import HTMLParser
ROOT = Path(__file__).resolve().parent.parent
BANNED = [r"coles", r"708702", r"192\.168\.", r"\b10\.\d+\.\d+\.\d+\b", r"sk_(live|test)_", r"whsec_", r"rk_(live|test)_", r"179172", r"gmail\.com", r"me\.com"]
class P(HTMLParser):
    def __init__(s): super().__init__(); s.refs=[]; s.ids=set()
    def handle_starttag(s, tag, a):
        a=dict(a)
        if a.get("id"): s.ids.add(a["id"])
        for k in ("href","src"):
            if a.get(k): s.refs.append((tag,a[k]))
bad=0; n=0
pages={p for p in ROOT.rglob("*.html") if ".git" not in p.parts and "shots" not in p.parts}
parsed={}
for f in sorted(pages):
    p=P(); p.feed(f.read_text(encoding="utf-8")); parsed[f]=p
for f,p in parsed.items():
    rel=f.relative_to(ROOT)
    for tag,r in p.refs:
        n+=1
        if r.startswith(("mailto:","http://","https://","//")): continue
        path,_,frag=r.partition("#")
        if path in ("/monitoring","/monitoring/"):
            continue  # sibling project Pages site (separate repo)
        if r.startswith("#"):
            if frag not in p.ids: print(f"{rel}: missing anchor {r}"); bad+=1
            continue
        if not path.startswith("/"): print(f"{rel}: relative link {r}"); bad+=1; continue
        t=ROOT/path.lstrip("/")
        if path.endswith("/"): ok=(t/"index.html").exists()
        else:
            ok=t.is_file()
            if t.is_dir(): print(f"{rel}: folder link without trailing slash {r}"); bad+=1; continue
        if not ok: print(f"{rel}: broken {r}"); bad+=1
        elif frag and path.endswith("/") and (t/"index.html") in parsed and frag not in parsed[t/"index.html"].ids:
            print(f"{rel}: missing anchor {r}"); bad+=1
    txt=f.read_text(encoding="utf-8")
    # /queue/ is a hidden operator page; full requester emails on it were approved.
    skip_pii = str(rel) in {"queue/index.html"}
    pii = {r"179172", r"gmail\.com", r"me\.com"}
    for b in BANNED:
        if skip_pii and b in pii: continue
        if re.search(b,txt,re.I): print(f"{rel}: banned pattern {b}"); bad+=1
for extra in ["config.js","assets/site.js","assets/style.css","assets/sort.js","README.md"]:
    fp=ROOT/extra
    if fp.exists():
        txt=fp.read_text(encoding="utf-8")
        for b in BANNED:
            if re.search(b,txt,re.I): print(f"{extra}: banned pattern {b}"); bad+=1
print(f"checked {len(parsed)} pages, {n} refs, problems: {bad}")
sys.exit(1 if bad else 0)
