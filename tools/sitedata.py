"""Shared constants for the Universal Portal static site generator."""
VERSION = "v3"
VERSION_DATE = "28 Nov 2026, 10:21 PM AEDT"
VERSION_LABEL = f"{VERSION} · {VERSION_DATE}"

SITE_NAME = "Universal Portal"
REGISTER_TO = "calamaro+register@mail.grokbot.com"
NEWTENANT_TO = "calamaro@mail.grokbot.com"

# Pages: slug -> (menu title, h1)
PAGES = [
    ("", "Home", "Universal Portal"),
    ("register", "Register", "Register an account"),
    ("plans", "Plans & tokens", "Plans & tokens (DEMO)"),
    ("account", "Account lookup", "Account lookup"),
    ("how-it-works", "How it works", "How it works"),
    ("faq", "FAQ", "Frequently asked questions"),
    ("terms", "Terms & Privacy", "Terms & Privacy (stub)"),
]
