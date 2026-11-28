# Universal Portal (static site)

Target: https://universalportal-amoeoo.github.io/ — repo `universalportal-amoeoo/universalportal-amoeoo.github.io` (branch `main`, GitHub Pages from root).
Status: built locally, **not pushed** (the GitHub organisation `universalportal-amoeoo` must be created by Aung first).

Purpose: registration, account status, privilege, token quota and demo token requests for the AOAPIC *New Tenant* email flow.
Static site, no backend, no secrets, **no payment provider** (payments are demo only). Everything that needs a record happens by email
and is approved by Aung (`calamaro+register@mail.grokbot.com`). The handler lives in the automation kit (`aoapic-new-tenant/registry/register_inbound.py`).

## Layout
```
index.html            Home            register/   Register (mailto REGISTER with prefilled body)
plans/                Plans & tokens (Buy (demo) = mailto "TOKEN REQUEST <plan>")
account/              Account lookup (statement is emailed; sample table is dummy data)
how-it-works/ faq/ terms/ history/ (history/v1/ snapshot)
config.js             public config: mailboxes, Giscus ids, GoatCounter code (all optional, no secrets)
assets/               style.css, sort.js (table sorting), site.js
The numbered menu also links to the sibling Monitoring provision site at `/monitoring/` (separate repo, not in this tree).
tools/                build.py (generates the HTML), linkcheck.py, shots.py, jstest.html (headless JS self-test)
data/visitors.json    empty visitor data ("not collected")
```
Regenerate pages: `python3 tools/build.py` (edit the version label in `tools/sitedata.py`). Check: `python3 tools/linkcheck.py`.
Preview: `python3 -m http.server 8765` then `python3 tools/shots.py`. JS self-test: open `/tools/jstest.html` (result in the page title).

## To switch on (Aung)
1. Create the free GitHub org `universalportal-amoeoo`, then the repo, push, Settings > Pages > main / root.
2. Giscus: enable Discussions on the portal repo, run giscus.app, fill `giscus` in `config.js` (comments show "not configured" until then).
3. Optional GoatCounter: create a site, put its code in `config.js` `goatcounter`.
4. Review Terms & Privacy (stubs), and the open decisions listed in `aoapic-new-tenant/registry/REGISTRATION.md`.

The site is public and indexable (it is a public portal): it contains no personal data and only example.com sample rows.
