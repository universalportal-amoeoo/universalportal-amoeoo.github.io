#!/usr/bin/env python3
"""Full-height PNG per page with headless Chrome. Serve the repo root first: python3 -m http.server 8765"""
import subprocess, sys
from pathlib import Path
BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8765"
OUT = Path(__file__).resolve().parent.parent / "shots"; OUT.mkdir(exist_ok=True)
FL = ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars"]
for slug, name in [("", "home"), ("register", "register"), ("plans", "plans"), ("account", "account"), ("how-it-works", "how-it-works"), ("faq", "faq"), ("terms", "terms"), ("history", "history"), ("history/v1", "history-v1")]:
    url = f"{BASE}/{slug}/" if slug else f"{BASE}/"
    subprocess.run(FL + ["--window-size=1200,%d" % int(sys.argv[2] if len(sys.argv) > 2 else (700 if slug == "history" else 1900)), "--virtual-time-budget=5000", f"--screenshot={OUT}/{name}.png", url], capture_output=True)
    print("shot", name)
