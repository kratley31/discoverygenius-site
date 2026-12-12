#!/usr/bin/env python3
"""Generate discoverygenius.com: the law-oriented Mac apps.

    python3 tools/build.py [--sync <path to KRsRepo>/tools/mac_apps.json]

App facts (features, prices, checkout and download links, privacy) live in sottoapps.com's
tools/mac_apps.json, the single source of truth. --sync copies this site's apps from there into
data/apps.json; the build itself reads only data/. Edit the JSON, not the HTML.
"""
import hashlib
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
e = html.escape


def sync(src: Path):
    full = json.loads(src.read_text())
    site = json.loads((ROOT / "data" / "site.json").read_text())
    by_slug = {a["slug"]: a for a in full["apps"]}
    apps = [by_slug[s] for s in site["apps"]]
    out = {k: full[k] for k in ("activations", "education_discount_percent", "privacy_updated")}
    out["apps"] = apps
    (ROOT / "data" / "apps.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print("synced", ", ".join(a["slug"] for a in apps))


if "--sync" in sys.argv:
    sync(Path(sys.argv[sys.argv.index("--sync") + 1]))

SITE = json.loads((ROOT / "data" / "site.json").read_text())
DATA = json.loads((ROOT / "data" / "apps.json").read_text())
APPS = DATA["apps"]
EDU = DATA["education_discount_percent"]
B = SITE["bundle"]
CSS_V = hashlib.sha1((ROOT / "assets" / "site.css").read_bytes()).hexdigest()[:8]
SUPPORT = SITE["support_url"]


def head(title, description, path, accent=None):
    style = f"<style>:root{{--accent:{accent}}}</style>" if accent else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="https://{SITE["domain"]}/{path}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<link rel="stylesheet" href="/assets/site.css?v={CSS_V}">
{style}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="wrap">
<nav class="top" aria-label="Site">
  <a class="brand" href="/">Discovery <b>Genius</b></a>
  <span><a href="/#apps">Apps</a> &nbsp;·&nbsp; <a href="{SUPPORT}">Support</a></span>
</nav>
</div>
"""


def foot(app=None):
    links = []
    if app:
        links += [f'<a href="/{app["slug"]}/privacy/">Privacy</a>',
                  f'<a href="{SUPPORT}?app={app["slug"]}">Support</a>']
    links += ['<a href="/#apps">All apps</a>', '<a href="https://sottoapps.com/">Sotto Apps</a>']
    return f"""<footer><div class="wrap foot"><span>© Sotto Apps · {e(SITE["maker"])}</span><nav aria-label="Footer">{"".join(links)}</nav></div></footer>
</body>
</html>
"""


def home():
    cards = "\n".join(f"""<a class="app" style="--c:{a["accent"]}" href="/{a["slug"]}/">
  <span class="cat">{e(a["category"])}</span>
  <h3>{e(a["name"])}</h3>
  <p>{e(a["summary"])}</p>
  <span class="meta">{e(a["price"])} · free {a.get("trial_days", 14)}-day trial →</span>
</a>""" for a in APPS)
    return head(f'{SITE["brand"]} — {SITE["tagline"]}', SITE["intro"], "") + f"""
<main id="main" class="wrap">
  <div class="hero">
    <p class="eyebrow">For Mac</p>
    <h1>{e(SITE["tagline"])}</h1>
    <p class="lede">{e(SITE["intro"])}</p>
    <p class="facts">Try any app free · buy once, use on {DATA["activations"]} Macs · law students and teachers save {EDU}% · firms: <a href="{SUPPORT}?type=pricing">special pricing</a></p>
  </div>
  <section id="apps" aria-labelledby="apps-h">
    <h2 id="apps-h">The apps</h2>
    <div class="apps">
{cards}
    </div>
  </section>
  <section aria-labelledby="bundle-h">
    <div class="bundle">
      <div><h2 id="bundle-h">{e(B["name"])}, {e(B["price"])}</h2><p>{e(B["text"])}</p></div>
      <a class="btn btn--primary" href="{e(B["checkout_url"])}">Get all four — {e(B["price"])}</a>
    </div>
  </section>
  <section aria-labelledby="priv-h">
    <h2 id="priv-h">Your case files stay with you.</h2>
    <p class="lede">None of these apps has an account, analytics or tracking. Documents, video, notes and transcripts are kept on your Mac, and the AI and transcription features run on the Mac itself. The only connections are a weekly license check with our reseller and, when you ask, an update check. (The first time you transcribe, macOS may also download its speech model from Apple.)</p>
  </section>
</main>
""" + foot()


def app_page(a):
    price = a["price"]
    feats = "\n".join(f'<div class="feature"><h3>{e(f["title"])}</h3><p>{e(f["text"])}</p></div>' for f in a["features"])
    lede = "\n".join(f'<p class="lede">{e(p)}</p>' for p in a["description"])
    priv = "\n".join(f"<li>{e(p)}</li>" for p in a["privacy"])
    included = "\n".join(f"<li>{e(x)}</li>" for x in [
        f"One license covers {DATA['activations']} Macs",
        f"{a.get('trial_days', 14)}-day free trial with every feature",
        "Pay once: no subscription, no account",
        "Free updates for every 1.x version",
    ])
    shot = ""
    if a.get("screenshot"):
        w, h = a.get("screenshot_size", [1600, 1000])
        shot = (f'  <figure class="shot"><img src="/{e(a["slug"])}/img/{e(Path(a["screenshot"]).name)}" '
                f'alt="{e(a.get("screenshot_alt", ""))}" width="{w}" height="{h}" loading="lazy"></figure>\n')
    where = a.get("license_where", a["name"] + " ▸ Settings")
    where_end = "" if where.endswith("…") else "."
    return head(f'{a["name"]} for Mac — {a["tagline"]}', a["summary"], a["slug"] + "/", a["accent"]) + f"""
<main id="main" class="wrap">
  <div class="hero">
    <p class="eyebrow">{e(a["category"])} · Mac</p>
    <h1>{e(a["name"])}<span class="m">.</span></h1>
    <p class="tagline">{e(a["tagline"])}</p>
    {lede}
    <div class="cta">
      <a class="btn btn--primary" href="{e(a["download_url"])}">Download free trial</a>
      <a class="btn btn--ghost" href="{e(a["checkout_url"])}">Buy — {e(price)}</a>
    </div>
    <p class="facts">{e(a["requirements"])} · {DATA["activations"]} Macs per license</p>
  </div>
{shot}  <section aria-labelledby="what">
    <h2 id="what">{e(a["features_heading"])}</h2>
    <div class="features">
{feats}
    </div>
  </section>
  <section aria-labelledby="buy" id="pricing">
    <h2 id="buy">Try it free. Buy it once.</h2>
    <div class="pricing">
      <div class="price-card">
        <span class="label">{e(a["name"])} license</span>
        <div class="price"><b>{e(price)}</b><span>one time</span></div>
        <ul>
{included}
        </ul>
        <a class="btn btn--primary" href="{e(a["checkout_url"])}">Buy {e(a["name"])} — {e(price)}</a>
      </div>
      <div class="deals">
        <div class="deal">
          <h3>All four apps, {e(B["price"])}</h3>
          <p>{e(B["text"])}</p>
          <a href="{e(B["checkout_url"])}">Get all four — {e(B["price"])} →</a>
        </div>
        <div class="deal">
          <h3>Firms and teams</h3>
          <p>Licenses for a firm, a clinic, a public defender’s office or a nonprofit? We’re glad to work something out.</p>
          <a href="{SUPPORT}?app={a["slug"]}&amp;type=pricing">Ask about special pricing →</a>
        </div>
        <div class="deal">
          <h3>Law students and teachers: {EDU}% off</h3>
          <p>Tell us your school and we’ll send a code. Writing from your school email gets it to you fastest.</p>
          <a href="{SUPPORT}?app={a["slug"]}&amp;type=edu">Ask for the education discount →</a>
        </div>
        <div class="deal">
          <h3>Already bought it?</h3>
          <p>Your license key is in the receipt email from Polar, our reseller. Paste it into {e(where)}{where_end}</p>
          <a href="{SUPPORT}?app={a["slug"]}">Get help →</a>
        </div>
      </div>
    </div>
  </section>
  <section aria-labelledby="priv" class="privacy">
    <h2 id="priv">Private by default.</h2>
    <ul>
{priv}
    </ul>
    <p class="facts"><a href="/{a["slug"]}/privacy/">Read the full privacy policy</a></p>
  </section>
</main>
""" + foot(a)


def updates_item(a):
    if a.get("updates") == "sparkle":
        return (f'<li><strong>Updates.</strong> If you allow automatic update checks, {e(a["name"])} downloads a small list of '
                'versions from sottoapps.com and, when you choose to install one, the update itself from GitHub.</li>')
    return (f'<li><strong>Updates.</strong> Only when you choose Check for Updates, {e(a["name"])} reads a small version '
            'file from sottoapps.com. New versions download from the app’s web page, in your browser.</li>')


def privacy_page(a):
    items = "\n".join(f"<li>{e(p)}</li>" for p in a["privacy"])
    extra = "".join(f"<li>{e(x)}</li>" for x in a.get("privacy_connections", []) if not x.startswith("Update check:"))
    return head(f'{a["name"]} — Privacy policy', f'How {a["name"]} handles your data.', a["slug"] + "/privacy/", a["accent"]) + f"""
<main id="main" class="wrap prose">
  <div class="hero">
    <p class="eyebrow">{e(a["name"])} · Privacy policy</p>
    <h1>Privacy<span class="m">.</span></h1>
    <p class="facts">Last updated {e(DATA["privacy_updated"])}</p>
  </div>
  <h3>The short version</h3>
  <p>{e(a["name"])} works on your Mac. It has no analytics, no advertising and no tracking, and we never receive your files or what you do with them.</p>
  <h3>What stays on your Mac</h3>
  <ul>
{items}
  </ul>
  <h3>The only connections it makes</h3>
  <ul>
    <li><strong>License check.</strong> When you activate, and about once a week after that, {e(a["name"])} sends your license key, a random activation ID and your Mac’s name to Polar (polar.sh), the reseller that processed your purchase, to confirm the license is valid. Nothing else is sent. During the free trial no license check is made.</li>
    {updates_item(a)}
    {extra}
  </ul>
  <h3>Purchases</h3>
  <p>Payments are handled by Polar Software, Inc., our merchant of record, under <a href="https://polar.sh/legal/privacy-policy">its privacy policy</a>. We see your name, email address, country and what you bought, so we can support your license. We never see your card details.</p>
  <h3>Contact</h3>
  <p>Questions about privacy: <a href="mailto:{SITE["contact"]}">{SITE["contact"]}</a>.</p>
  <p>{e(SITE["maker"])}</p>
</main>
""" + foot(a)


def main():
    (ROOT / "index.html").write_text(home())
    for a in APPS:
        (ROOT / a["slug"] / "privacy").mkdir(parents=True, exist_ok=True)
        (ROOT / a["slug"] / "index.html").write_text(app_page(a))
        (ROOT / a["slug"] / "privacy" / "index.html").write_text(privacy_page(a))
    (ROOT / "CNAME").write_text(SITE["domain"] + "\n")
    (ROOT / "404.html").write_text(head("Not found — " + SITE["brand"], "Page not found.", "404.html") +
                                   '<main id="main" class="wrap"><div class="hero"><h1>Not found<span class="m">.</span></h1>'
                                   '<p class="lede"><a href="/">See the apps</a>.</p></div></main>' + foot())
    print("built", len(APPS), "app pages")


if __name__ == "__main__":
    main()
