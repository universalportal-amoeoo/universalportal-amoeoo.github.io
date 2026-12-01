#!/usr/bin/env python3
"""Generate the Universal Portal static site (plain HTML) into the repo root.

    python3 tools/build.py            # writes index.html, <slug>/index.html, history/, robots.txt, 404.html
Edit tools/sitedata.py for the version label. No network access, no secrets.
"""
from __future__ import annotations
import html, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sitedata import *  # noqa

ROOT = Path(__file__).resolve().parent.parent
E = html.escape


def href(slug: str) -> str:
    return "/" if not slug else f"/{slug}/"


GATE_HEAD = """<script>(function(){try{if(sessionStorage.getItem('up-gate')==='1')document.documentElement.classList.add('unlocked')}catch(e){}document.documentElement.classList.add('gate-on');})();</script>
<style>html.gate-on:not(.unlocked) body>*:not(#site-gate){display:none!important}html.gate-on:not(.unlocked) body{margin:0;background:#e8e8e8}html.unlocked #site-gate{display:none!important}</style>
"""
GATE_HTML = """<div id="site-gate" role="dialog" aria-labelledby="gate-title" aria-modal="true">
<div class="gate-card">
<div class="hd" id="gate-title">Sign in</div>
<div class="bd">
<p class="small">The login screen only hides pages in the browser; it is not real security.</p>
<form id="gate-form">
<label>Username <input type="text" name="user" autocomplete="username" required maxlength="80"></label>
<label>Password <input type="password" name="pass" autocomplete="current-password" required maxlength="200"></label>
<p id="gate-err" hidden>That username or password is not right.</p>
<div class="ft"><button type="submit" class="btn go" style="margin-left:0">Sign in</button></div>
</form>
</div>
</div>
</div>
"""


def head(title: str, desc: str, noindex: bool = False) -> str:
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} · {SITE_NAME}</title>
<meta name="description" content="{E(desc)}">
{robots}
<link rel="stylesheet" href="/assets/style.css">
{GATE_HEAD}</head>
<body>
{GATE_HTML}"""


def topbar(cur: str) -> str:
    items = "".join(
        f'<li><a href="{href(s)}"{" aria-current=\"page\"" if s == cur else ""}>{E(t)}</a></li>' for s, t, _ in PAGES)
    items += '<li><a href="/monitoring/">Monitoring provision</a></li>'
    items += '<li><a href="#gate-logout" id="gate-logout">Log out</a></li>'
    return f"""<header class="topbar"><div class="in">
<a class="brand" href="/">{SITE_NAME}</a><span class="testflag">DEMO</span>
<nav aria-label="Site"><ol class="site-menu">{items}</ol></nav>
</div></header>
<div class="uvbar">Unique visitors (this page): <span class="uv"><b class="uvc">…</b></span></div>"""


def foot(page_title: str, extra: str = "") -> str:
    return f"""<footer>
<p class="meta">Page: <strong>{E(page_title)}</strong> · Version: <strong>{VERSION_LABEL}</strong></p>
<p class="meta">Universal Portal is a static site. It stores no accounts, passwords, card numbers or payment tokens; registration and account status run over email, and there are no real payments (demo only). Example data on this site uses example.com addresses and is not real. Folder links end with <code>/</code>.</p>
{extra}</footer>
<script src="/config.js"></script>
<script src="/assets/gate.js"></script>
<script src="/assets/sort.js"></script>
<script src="/assets/site.js"></script>
</body>
</html>
"""


def menu(items: list[tuple[str, str]]) -> str:
    return '<ol class="page-menu" aria-label="On this page">' + "".join(
        f'<li><a href="#{i}">{E(t)}</a></li>' for i, t in items) + "</ol>"


def versions_section(slug: str) -> str:
    return f"""<section class="card" id="versions">
<h2>Versions</h2>
<p>This is <strong>{VERSION_LABEL}</strong> (Melbourne time). Snapshots are under <a href="/history/">history/</a>.</p>
</section>"""


COMMENTS = """<section class="card" id="comments">
<h2>Planning &amp; comments</h2>
<div id="comments-mount"></div>
</section>"""


def page(slug: str, kicker: str, intro: str, sections: list[tuple[str, str, str]], *, comments=True, versions=True) -> str:
    title = next(t for s, _, t in PAGES if s == slug)
    mt = next(m for s, m, _ in PAGES if s == slug)
    ids = [(i, t) for i, t, _ in sections]
    if comments:
        ids.append(("comments", "Planning & comments"))
    if versions:
        ids.append(("versions", "Versions"))
    body = "".join(f'<section class="card" id="{i}"><h2>{E(t)}</h2>{c}</section>\n' for i, t, c in sections)
    return (head(title, intro[:150]) + topbar(slug)
            + f"""
<main>
<p class="kicker">{SITE_NAME}</p>
<h1>{E(title)}</h1>
<p class="ver"><a href="/history/">{VERSION_LABEL}</a></p>
<p class="lede">{intro}</p>
{menu(ids)}
{body}{COMMENTS if comments else ""}
{versions_section(slug) if versions else ""}
</main>
""" + foot(mt))


# ---------------------------------------------------------------- content
def tbl(headers: list[str], rows: list[list[str]], sortable=True) -> str:
    th = "".join(f"<th>{E(h)}</th>" for h in headers)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tblwrap"><table class="{"sortable" if sortable else ""}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


TESTBOX = ('<div class="notice"><span class="test">DEMO / TEST MODE.</span> Nothing on this site takes real money and no payment '
           'provider is connected. “Buy (demo)” only opens an email asking Aung for tokens; he grants them by hand.</div>')


def home() -> str:
    feats = tbl(["#", "Feature", "How it works", "Status", "Page"], [
        ["1", "Registration", "A prefilled email to the portal inbox; Aung approves it by email and sets your privilege and starting tokens", "Ready (email handler is a stub)", '<a href="/register/">Register</a>'],
        ["2", "Account status", "Active, Pending or Suspended, held in the operator’s registry", "Ready (emailed on request)", '<a href="/account/">Account lookup</a>'],
        ["3", "Privilege and token quota", "Privilege (requester, approver or admin) plus tokens; 1 token = 1 ACI tenant request", "Ready", '<a href="/plans/">Plans &amp; tokens</a>'],
        ["4", "Get tokens", "Demo token request by email; Aung grants tokens by hand (no real payment)", "Demo only", '<a href="/plans/">Plans &amp; tokens</a>'],
        ["5", "New Tenant request", "Email “New Tenant” to the bot, fill the ACI-style intake, Aung approves", "Ready (no apply step)", '<a href="/how-it-works/">How it works</a>'],
    ])
    return page("", "", "Universal Portal is the front door for the AOAPIC lab automation: register, check your account status, privilege and token quota, ask for more tokens, then request a new ACI tenant by email. It is a static site, so everything that needs a record happens by email and is approved by a person.", [
        ("about", "What the portal is", """<p>Universal Portal gives people a single place to get an <strong>account</strong>, a <strong>token quota</strong> and a way to <strong>ask for tokens</strong>. The tokens are spent by the AOAPIC <em>New Tenant</em> email flow: each tenant request costs 1 token. Only an account that is <strong>Active</strong>, has the <strong>requester</strong> privilege (or higher) and has at least 1 token left can open a request.</p>
<p>AOAPIC is Cisco’s shared Always-On ACI sandbox, so a tenant created through the flow can be wiped or changed by other users. The portal does not apply anything to the APIC itself; the email flow stops at an approval email.</p>""" + TESTBOX),
        ("features", "What you can do", feats),
        ("start", "Start here", """<ol>
<li><a href="/register/">Register</a> with your name, email address and reason. Aung approves by email.</li>
<li>Aung sets your privilege and starting tokens when he approves. Later, ask for more on <a href="/plans/">Plans &amp; tokens</a> (demo).</li>
<li>Email <a data-newtenant href="mailto:calamaro@mail.grokbot.com?subject=New%20Tenant">calamaro@mail.grokbot.com</a> with the subject <code>New Tenant</code> to start a tenant request.</li></ol>"""),
        ("not-collected", "Not collected", """<ul>
<li><strong>Real payments:</strong> none. no payment provider is connected; tokens are granted by hand.</li>
<li><strong>Giscus comments:</strong> not configured. The portal repo needs Discussions enabled and its ids set in <code>config.js</code>.</li>
<li><strong>Visitor counts:</strong> not collected. No collector is connected yet; GoatCounter needs a site code in <code>config.js</code>.</li>
<li><strong>Real user list:</strong> none. The registry used by the email flow currently holds example.com sample users only.</li></ul>"""),
    ])


def reg_form(*, with_plan: bool = False, heading: str = "Register an account") -> str:
    """APIC-style registration dialog. Same fields on /register/ and /plans/; plan select only on /plans/."""
    plan_row = ""
    if with_plan:
        opts = '<option value="">Choose a plan</option>' + "".join(
            f'<option value="{k}" data-name="{n}" data-tokens="{t}">{n} ({t} tokens)</option>'
            for k, n, t, _ in PLANS)
        plan_row = (
            '<div class="row"><label for="f-plan">Plan<span class="req">required</span></label>'
            f'<div class="f"><select id="f-plan" name="plan" required>{opts}</select>'
            '<div class="hint">This is a request only. Aung sets your privilege and starting tokens when he approves. There is nothing to pay (demo only).</div></div></div>'
        )
    return f"""<div class="dlg" role="group" aria-label="Register">
<div class="hd"><span>{heading}</span><span aria-hidden="true">×</span></div>
<form id="reg-form" novalidate><div class="bd">
<div class="row"><label for="f-name">Name<span class="req">required</span></label><div class="f"><input type="text" id="f-name" name="name" required maxlength="80" autocomplete="name"></div></div>
<div class="row"><label for="f-email">Email<span class="req">required</span></label><div class="f"><input type="email" id="f-email" name="email" required maxlength="120" autocomplete="email"><div class="hint">You must send the registration email from this same address.</div></div></div>
<div class="row"><label for="f-org">Organisation</label><div class="f"><input type="text" id="f-org" name="org" maxlength="120" autocomplete="organization"></div></div>
<div class="row"><label for="f-reason">Reason<span class="req">required</span></label><div class="f"><textarea id="f-reason" name="reason" rows="3" required maxlength="300"></textarea><div class="hint">What will you use ACI tenants for? One or two lines.</div></div></div>
{plan_row}
<div class="row"><label>&nbsp;</label><div class="f"><label style="width:auto;text-align:left;padding:0"><input type="checkbox" required> I have read the <a href="/terms/">Terms &amp; Privacy</a> stub.</label></div></div>
</div><div class="ft"><button class="btn alt" type="reset">Cancel</button><button class="btn go" type="submit">Submit</button></div></form></div>
<div id="reg-out" hidden><div class="notice info">Your email app should open with the message filled in. If it did not, copy the text below into a new email to <code>calamaro+register@mail.grokbot.com</code> with the subject <code>REGISTER</code>, or use <a id="reg-mail" href="mailto:calamaro+register@mail.grokbot.com?subject=REGISTER">this link</a>.</div>
<textarea id="reg-text" rows="9" readonly style="width:100%;font:12px Consolas,monospace"></textarea></div>"""


def register() -> str:
    noscript = ('<noscript><div class="notice warn">JavaScript is off. Email <code>calamaro+register@mail.grokbot.com</code> '
                'with subject <code>REGISTER</code> and lines <code>name:</code>, <code>email:</code>, <code>organisation:</code>, <code>reason:</code>.</div></noscript>')
    return page("register", "", "Registration is an email to the portal inbox, prefilled from this form. There is no backend, so nothing you type here is sent anywhere until you press Send in your own mail app. You do not choose your own privilege or tokens: Aung assigns them when he approves.", [
        ("form", "Registration form", reg_form() + noscript +
         '<p class="small">To pick a plan at the same time, use the registration form on <a href="/plans/">Plans &amp; tokens</a>.</p>'),
        ("what-happens", "What happens next", """<ol>
<li>The portal inbox receives your <code>REGISTER</code> email and creates a <strong>Pending</strong> record with an account ID such as <code>UP-0004</code>.</li>
<li>Aung gets an approval email with <strong>Approve</strong> and <strong>Deny</strong> buttons. He chooses your <strong>privilege</strong> (<code>requester</code>, <code>approver</code> or <code>admin</code>) and your starting <strong>tokens</strong>, for example <code>APPROVE-USER UP-0004 privilege=requester tokens=10</code>. Only his decision counts. The plan you asked for is a request only.</li>
<li>You get an email with the outcome. If approved, your account is <strong>Active</strong> with the privilege and tokens he set.</li></ol>
<p class="small">Typical timing is not collected: approval depends on when Aung reads the email.</p>"""),
        ("data", "What you share", "<p>Your name, email address, organisation and reason, by email, and nothing else. Please never include passwords, card numbers or APIC credentials. See <a href=\"/terms/\">Terms &amp; Privacy</a>.</p>"),
    ])


PLANS = [("starter", "Starter", 10, "Try the flow and request a few tenants."),
         ("team", "Team", 25, "A small group sharing one account."),
         ("pro", "Pro", 100, "Regular lab use.")]


def plans() -> str:
    cards = "".join(f"""<div class="plan"><h3>{n}</h3><div class="big">{t} tokens</div>
<p class="small">= {t} tenant requests · price: none (demo)</p><p>{d}</p>
<p><button type="button" class="btn go" data-register-plan="{k}" style="margin-left:0">Register for this plan</button></p>
<p class="small">Already registered? Use Buy (demo) below after entering your account ID.</p>
<a class="btn alt" data-plan="{k}" data-tokens="{t}" data-name="{n}" href="mailto:calamaro+register@mail.grokbot.com?subject=TOKEN%20REQUEST%20{k}" aria-disabled="true">Buy (demo)</a></div>""" for k, n, t, d in PLANS)
    table = tbl(["Plan", "Tokens", "Tenant requests", "Price", "New users", "Existing users"],
                [[n, str(t), str(t), "none (demo)",
                  f'<button type="button" class="btn go" data-register-plan="{k}" style="margin-left:0">Register for this plan</button>',
                  f"Email <code>TOKEN REQUEST {k}</code>; Aung grants by hand"] for k, n, t, _ in PLANS])
    noscript = ('<noscript><div class="notice warn">JavaScript is off. Email <code>calamaro+register@mail.grokbot.com</code> '
                'with subject <code>REGISTER</code> and lines <code>name:</code>, <code>email:</code>, <code>organisation:</code>, '
                '<code>reason:</code>, <code>plan:</code> (starter, team or pro).</div></noscript>')
    notice = (
        '<div class="notice"><span class="test">Aung approves every registration.</span> '
        'He sets your privilege and your starting tokens himself. The plan you pick is a request only; it does not grant tokens automatically. '
        'Payment is demo only: there is nothing to pay, and no payment provider is connected.</div>'
        '<p>New users: press <strong>Register for this plan</strong> to fill the form below, then Submit. That opens a <code>REGISTER</code> email to '
        '<code>calamaro+register@mail.grokbot.com</code> with the plan already filled in. The same form, without a plan choice, is on '
        '<a href="/register/">Register</a>.</p>'
        '<p>Existing users: enter your account ID and press <strong>Buy (demo)</strong> to ask Aung for more tokens. That is also a demo email, not a payment.</p>'
    )
    return page("plans", "", "Tokens are the quota for tenant requests: 1 token = 1 request. New users can register for a plan on this page. This is a demo: no payment provider is connected and no money changes hands. Aung approves each registration and sets privilege and tokens by hand.", [
        ("test", "Demo only", TESTBOX + notice + '<p>Never send a card number, password or any credential by email. There is nothing to pay.</p>'),
        ("buy", "Choose a plan", f"""<div class="row"><label for="acct-id"><strong>Your account ID</strong> <span class="small">(existing users, for Buy demo)</span></label>
<input type="text" id="acct-id" placeholder="UP-0000" maxlength="7" style="font:13px Arial;padding:6px 8px;border:1px solid #c6c6c6;width:140px;margin-left:8px">
<span id="acct-msg" class="small" style="margin-left:8px"></span></div><div class="plans">{cards}</div>
<p class="small">Buy (demo) opens an email with the subject <code>TOKEN REQUEST &lt;plan&gt;</code> and your account ID in the body. Send it from your registered address. Aung then replies with a grant, which adds the tokens to your account.</p>"""),
        ("register", "Register for a plan",
         notice + reg_form(with_plan=True, heading="Register for a plan") + noscript),
        ("table", "Plan table", table),
        ("open", "Open decisions", "<ul><li>Real payments: not planned for now.</li><li>Token expiry: not decided.</li><li>Whether tokens are refunded when a request is denied: not decided (current design: the token is debited when the request is approved, not when it is opened).</li></ul>"),
    ])


def account() -> str:
    sample = tbl(["Account", "Email (example)", "Status", "Privilege", "Tokens granted", "Used", "Remaining"], [
        ["UP-0001", "jane@example.com", '<span class="st-active">Active</span>', "requester", "10", "3", "7"],
        ["UP-0002", "inactive@example.com", '<span class="st-susp">Suspended</span>', "requester", "10", "1", "9"],
        ["UP-0003", "quota@example.com", '<span class="st-active">Active</span>', "requester", "5", "5", "0"],
        ["UP-0004", "pending@example.com", '<span class="st-pend">Pending</span>', "none", "0", "0", "0"],
        ["UP-0005", "viewer@example.com", '<span class="st-active">Active</span>', "none", "10", "0", "10"],
    ])
    return page("account", "", "There is no public account data on this site. Your status, privilege and token balance are emailed to your registered address when you ask.", [
        ("how", "Get your account statement", """<p>Send an email from your <em>registered</em> address with the subject <code>ACCOUNT STATUS</code>. The statement is emailed back to that same address only, so nobody else can read it.</p>
<p><a class="btn go" id="acct-mail" href="mailto:calamaro+register@mail.grokbot.com?subject=ACCOUNT%20STATUS" style="margin-left:0">Email me my account statement</a></p>"""),
        ("statuses", "Statuses", """<ul><li><span class="st-pend">Pending</span>: registered, waiting for Aung’s approval. Cannot open tenant requests.</li><li><span class="st-active">Active</span>: approved. Can open requests if the privilege is requester or higher and tokens remain.</li><li><span class="st-susp">Suspended</span>: blocked by the operator. Requests are declined.</li></ul>
<h3>Privileges</h3>""" + tbl(["Privilege", "Can open tenant requests", "Meaning"], [["none", "No", "Registered but not given any rights (last row of the example below)"], ["requester", "Yes, with tokens", "Normal user"], ["approver", "Yes, with tokens", "Reserved for future delegated approval; today only Aung’s own address can approve a tenant"], ["admin", "Yes, with tokens", "Reserved for operators"]]) + """"""),
        ("sample", "Example statement data", '<div class="notice info">Dummy data: example.com addresses only. These are not real people or balances.</div>' + sample),
    ])


def how() -> str:
    boxes = ["1 Register", "2 Aung approves", "3 Privilege + tokens", "4 Ask for more (demo)", "5 Email “New Tenant”", "6 ACI-style intake", "7 Aung approves", "8 Next steps (no apply)"]
    svg = ['<svg viewBox="0 0 960 250" role="img" aria-label="Eight step flow from registration to approval" xmlns="http://www.w3.org/2000/svg" font-family="Arial,sans-serif" font-size="14">',
           '<defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8z" fill="#4a4a4a"/></marker></defs>']
    for i, t in enumerate(boxes):
        row, col = divmod(i, 4)
        x, y = 20 + col * 235, 25 + row * 115
        fill = "#e9f6f8" if i in (4, 5, 6) else "#e2e2e2"
        svg.append(f'<rect x="{x}" y="{y}" width="190" height="62" fill="{fill}" stroke="#9a9a9a"/><text x="{x+95}" y="{y+37}" text-anchor="middle" fill="#3f3f3f">{E(t)}</text>')
        if col < 3:
            svg.append(f'<line x1="{x+190}" y1="{y+31}" x2="{x+233}" y2="{y+31}" stroke="#4a4a4a" stroke-width="2" marker-end="url(#a)"/>')
    svg.append('<polyline points="820,87 820,106 115,106 115,138" fill="none" stroke="#4a4a4a" stroke-width="2" marker-end="url(#a)"/>')
    svg.append('<text x="20" y="235" fill="#6b6b6b" font-size="12">Teal boxes = the AOAPIC New Tenant email flow. Steps 2 and 7 are decisions only Aung can make.</text></svg>')
    steps = tbl(["#", "Step", "Who", "Channel", "Result"], [
        ["1", "Register", "You", "Prefilled email to <code>calamaro+register@mail.grokbot.com</code>, subject <code>REGISTER</code>", "Pending record, account ID assigned"],
        ["2", "Approve registration", "Aung", "Email buttons: <code>APPROVE-USER &lt;id&gt; privilege=… tokens=…</code> or <code>DENY-USER &lt;id&gt;</code>", "Account Active with the privilege and tokens Aung set, or denied"],
        ["3", "Account is ready", "Portal", "Email to you", "You see your privilege and token count"],
        ["4", "Ask for more tokens (demo)", "You", "“Buy (demo)” opens an email, subject <code>TOKEN REQUEST &lt;plan&gt;</code>. No payment.", "Aung gets a grant email: <code>GRANT-TOKENS &lt;id&gt; tokens=…</code> or <code>DENY-TOKENS &lt;id&gt;</code>"],
        ["5", "Request a tenant", "You", "Email <code>calamaro@mail.grokbot.com</code>, subject <code>New Tenant</code>", "Registry check: Active, privilege requester or higher, at least 1 token"],
        ["6", "Fill the intake", "You", "ACI-style intake email, reply with requirements", "Requirements validated, dry run (read-only)"],
        ["7", "Approve the tenant", "Aung", "Email buttons: APPROVE / DENY", "Decision recorded"],
        ["8", "After approval", "Operator", "Not part of this portal", "Apply step is not switched on; nothing is written to the APIC"],
    ])
    return page("how-it-works", "", "From registration to an approved tenant request: two approvals, both by Aung, both by email.", [
        ("flow", "Flow diagram", "<figure>" + "".join(svg) + "<figcaption>Original schematic.</figcaption></figure>"),
        ("steps", "Step by step", steps),
        ("rules", "Rules the flow enforces", "<ul><li>Only an account that is <strong>Active</strong>, has the <strong>requester</strong> privilege or higher (requester, approver, admin) and has at least 1 token can open a request; everyone else gets a decline email and Aung is flagged.</li><li>Aung sets privilege and tokens by hand, at registration and whenever he grants more. Nobody can set their own.</li><li>Only Aung’s approval counts; the same words from anyone else are ignored and flagged.</li><li>Nothing is applied to the APIC. AOAPIC is a shared sandbox that may be wiped.</li></ul>"),
    ])


def faq() -> str:
    qa = [("Why email instead of a login?", "GitHub Pages is static and cannot keep accounts or passwords safely. Email lets a person approve every step and keeps secrets off the site."),
          ("Is the login screen real security?", "The login screen only hides pages in the browser; it is not real security."),
          ("Where is my account data kept?", "In the operator’s registry file on the automation box, not on this site. Only the operator can read it."),
          ("What does 1 token buy?", "One tenant request through the New Tenant email flow."),
          ("What are privileges?", "Aung assigns one of none, requester, approver or admin when he approves your registration. You need requester or higher to open a tenant request. Approver and admin are reserved for later; today only Aung’s own address can approve a tenant."),
          ("How do I get more tokens?", "Press Buy (demo) on a plan. It opens an email to the portal inbox. Aung decides and grants tokens by hand. There is no payment and no payment provider."),
          ("Can I pay?", "No. Payments are demo only for now, so there is nothing to pay and no card is ever needed."),
          ("I never got an approval email.", "Check spam and confirm you sent the registration from the email address you entered. Timing is not guaranteed."),
          ("Is the AOAPIC tenant permanent?", "No. AOAPIC is a shared Always-On sandbox that can be reset or changed by other users.")]
    body = "".join(f"<h3>{E(q)}</h3><p>{E(a)}</p>" for q, a in qa)
    return page("faq", "", "Short answers about registration, tokens and the test phase.", [("questions", "Questions", body)])


def terms() -> str:
    return page("terms", "", "A placeholder for the real terms. Aung should review and replace it before the portal is used by anyone else.", [
        ("terms", "Terms (stub)", "<ul><li>The portal is an experiment in TEST mode. No service level, no warranty.</li><li>Tokens have no cash value, are granted by hand and may be reset.</li><li>The operator may suspend any account.</li><li>Do not send passwords, card numbers or credentials by email.</li></ul>"),
        ("privacy", "Privacy (stub)", "<ul><li>Collected by email: name, email address, organisation, reason.</li><li>Kept in the operator’s registry to run the quota and approval checks.</li><li>No payment provider is connected; this site never sees card details.</li><li>This site uses an anonymous visit counter (GoatCounter) only if one is configured; it is not collected today.</li><li>Ask for deletion by emailing <code>calamaro+register@mail.grokbot.com</code> with subject <code>DELETE ACCOUNT</code> (handler not built yet).</li></ul>"),
        ("review", "Needs review", "<p>This is not legal advice and has not been reviewed by a lawyer. Retention period: not decided.</p>"),
    ])


def history_index() -> str:
    t = tbl(["Version", "Date (Melbourne)", "Change", "Snapshot"], [
        [f"<strong>{VERSION}</strong> (current)", VERSION_DATE,
         "Request queue updated: NT-20261128-2157 is closed as a duplicate of NT-20261128-2003. NT-20261128-2003 is unchanged (intake_delivered).",
         f'<a href="/history/{VERSION}/">history/{VERSION}/</a>'],
        ["v4", "28 Nov 2026, 10:28 PM AEDT",
         "Hidden Request queue page at /queue/ (noindex, not in the site menu, not in a sitemap). One row per tenant request, with the requester’s full email, privilege and tokens left from the registry (or “not collected”), status, created and updated times in AEDT, and Approve / Reject mailto buttons to the +newtenant inbox. The page is rebuilt by gen_queue.py from on-disk request state.",
         '<a href="/history/v4/">history/v4/</a>'],
        ["v3", "28 Nov 2026, 10:21 PM AEDT",
         "Client-side login gate on every page (including history snapshots and 404). Username and password are checked in the browser only; a Log out link is in the menu. The login screen only hides pages in the browser; it is not real security.",
         '<a href="/history/v3/">history/v3/</a>'],
        ["v2", "28 Nov 2026, 10:15 PM AEDT",
         "Plans &amp; tokens: new-user registration form on this page, with a plan choice (Starter 10 / Team 25 / Pro 100 tokens, demo, no prices) prefilled in the REGISTER email. Each plan has a Register for this plan button. Aung still approves each registration and sets privilege and tokens by hand. /register/ is unchanged and linked from this page.",
         '<a href="/history/v2/">history/v2/</a>'],
        ["v1", "28 Nov 2026, 8:43 PM AEDT",
         "First build: Home, Register, Plans &amp; tokens (demo token requests by email), Account lookup, How it works, FAQ, Terms &amp; Privacy. Privilege and tokens are set by Aung at approval. No payment provider.",
         '<a href="/history/v1/">history/v1/</a>'],
    ])
    return (head("History", "Version history") + topbar("") + f"""
<main><p class="kicker">{SITE_NAME}</p><h1>History</h1>
<p class="ver">{VERSION_LABEL}</p>
<ol class="page-menu"><li><a href="#versions">Versions</a></li></ol>
<section class="card" id="versions"><h2>Versions</h2>{t}</section></main>""" + foot("History"))


def main() -> None:
    out = {"": home(), "register": register(), "plans": plans(), "account": account(), "how-it-works": how(), "faq": faq(), "terms": terms()}
    for slug, content in out.items():
        d = ROOT / slug if slug else ROOT
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(content, encoding="utf-8")
    (ROOT / "history").mkdir(exist_ok=True)
    (ROOT / "history" / "index.html").write_text(history_index(), encoding="utf-8")
    # Keep earlier snapshots (e.g. history/v1/) untouched; write only this version.
    snap = ROOT / "history" / VERSION
    snap.mkdir(parents=True, exist_ok=True)
    (snap / "index.html").write_text(out[""], encoding="utf-8")
    (snap / "plans").mkdir(exist_ok=True)
    (snap / "plans" / "index.html").write_text(out["plans"], encoding="utf-8")
    nf = head("Not found", "Page not found", True) + topbar("") + '<main><h1>Page not found</h1><p>Try the <a href="/">home page</a>.</p></main>' + foot("Not found")
    (ROOT / "404.html").write_text(nf, encoding="utf-8")
    (ROOT / "robots.txt").write_text("User-agent: *\nDisallow: /queue/\nAllow: /\n", encoding="utf-8")
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    print("built", len(out) + 3, "pages")


if __name__ == "__main__":
    main()
