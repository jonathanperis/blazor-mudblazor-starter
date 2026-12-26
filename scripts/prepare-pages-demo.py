#!/usr/bin/env python3
"""Place the published WebAssembly demo inside the built docs site for GitHub Pages.

Copies the publish output's wwwroot to <site>/demo/, rewrites <base href> in every page for the Pages path, drops
precompressed copies (GitHub Pages compresses responses itself), and verifies the boot assets exist. Run the
prerenderer (src/WebClient.Prerender) on the publish output first; app.html is the unrendered shell 404.html uses.
"""
import argparse
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise SystemExit(f"pages demo: {message}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default=str(ROOT / "artifacts/wasm/wwwroot"), help="published WebAssembly wwwroot")
    parser.add_argument("--site", default=str(ROOT / "docs/out"), help="built docs site")
    parser.add_argument("--base", default="/blazor-mudblazor-starter/demo/", help="URL path the demo is served from")
    args = parser.parse_args()

    source, site = Path(args.source), Path(args.site)
    require(args.base.startswith("/") and args.base.endswith("/"), "--base must start and end with /")
    require((source / "index.html").is_file(), f"missing published index.html in {source}; run dotnet publish first")
    require((site / "index.html").is_file(), f"missing built site in {site}; run the docs build first")
    target = site / "demo"
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(source, target, ignore=shutil.ignore_patterns("*.br", "*.gz"))

    ga_id = os.environ.get("PUBLIC_GA_ID", "").strip()
    ga_style = ""
    ga_body = ""
    if re.fullmatch(r"G-[A-Z0-9]+", ga_id, re.IGNORECASE) and not re.fullmatch(r"G-X+", ga_id, re.IGNORECASE):
        ga_style = (
            "    <style>\n"
            "      .analytics-consent {\n"
            "        position: fixed;\n"
            "        right: max(1rem, env(safe-area-inset-right));\n"
            "        bottom: max(1rem, env(safe-area-inset-bottom));\n"
            "        z-index: 1500;\n"
            "        box-sizing: border-box;\n"
            "        width: min(23rem, calc(100vw - 2rem));\n"
            "        padding: 1rem 1.1rem 1.1rem;\n"
            "        border: 2px solid #1c1b19;\n"
            "        background: #faf8f4;\n"
            "        color: #1c1b19;\n"
            "        box-shadow: 0 8px 24px rgb(0 0 0 / 0.25);\n"
            "        font-family: system-ui, -apple-system, sans-serif;\n"
            "      }\n"
            "      .analytics-consent[hidden] { display: none; }\n"
            "      .analytics-consent-title { margin: 0 0 0.35rem; font: 700 1.05rem/1.2 inherit; }\n"
            "      .analytics-consent-text { margin: 0 0 0.9rem; font-size: 0.92rem; line-height: 1.45; }\n"
            "      .analytics-consent-actions { display: flex; flex-wrap: wrap; gap: 0.6rem; }\n"
            "      .analytics-consent-actions button {\n"
            "        min-height: 44px;\n"
            "        padding: 0.5rem 1rem;\n"
            "        border: 2px solid #1c1b19;\n"
            "        border-radius: 4px;\n"
            "        font: 700 0.95rem/1 inherit;\n"
            "        cursor: pointer;\n"
            "      }\n"
            "      .analytics-consent-accept { background: #1c1b19; color: #faf8f4; }\n"
            "      .analytics-consent-decline { background: #faf8f4; color: #1c1b19; }\n"
            "      @media (prefers-color-scheme: dark) {\n"
            "        .analytics-consent { border-color: #f4f1ea; background: #16181f; color: #f4f1ea; }\n"
            "        .analytics-consent-actions button { border-color: #f4f1ea; }\n"
            "        .analytics-consent-accept { background: #f5c542; color: #16181f; }\n"
            "        .analytics-consent-decline { background: #16181f; color: #f4f1ea; }\n"
            "      }\n"
            "    </style>\n"
        )
        ga_body = (
            '    <section id="analytics-consent" class="analytics-consent" aria-labelledby="analytics-consent-title" hidden>\n'
            '      <p id="analytics-consent-title" class="analytics-consent-title">Analytics</p>\n'
            '      <p class="analytics-consent-text">\n'
            '        Can we count your visit with Google Analytics? It stays off, with no cookies, unless you accept.\n'
            '      </p>\n'
            '      <div class="analytics-consent-actions">\n'
            '        <button type="button" class="analytics-consent-accept" data-consent="granted">Accept</button>\n'
            '        <button type="button" class="analytics-consent-decline" data-consent="denied">Decline</button>\n'
            '      </div>\n'
            '    </section>\n'
            f'    <script data-ga-id="{ga_id}">\n'
            "      (() => {\n"
            "        const scriptEl = document.currentScript;\n"
            "        const id = scriptEl && scriptEl.dataset ? (scriptEl.dataset.gaId || '').trim() : '';\n"
            "        if (!/^G-[A-Z0-9]+$/i.test(id)) return;\n"
            "        const STORAGE_KEY = 'jonathanperis.analytics-consent';\n"
            "        window.dataLayer = window.dataLayer || [];\n"
            "        function gtag() { window.dataLayer.push(arguments); }\n"
            "        gtag('consent', 'default', {\n"
            "          ad_storage: 'denied',\n"
            "          ad_user_data: 'denied',\n"
            "          ad_personalization: 'denied',\n"
            "          analytics_storage: 'denied',\n"
            "          functionality_storage: 'denied',\n"
            "          personalization_storage: 'denied',\n"
            "          security_storage: 'denied',\n"
            "        });\n"
            "        let loaded = false;\n"
            "        const load = () => {\n"
            "          if (loaded) return;\n"
            "          loaded = true;\n"
            "          window.gtag = gtag;\n"
            "          gtag('js', new Date());\n"
            "          gtag('config', id);\n"
            "          const s = document.createElement('script');\n"
            "          s.async = true;\n"
            "          s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(id);\n"
            "          s.onload = () => { if (read() !== 'granted') clearCookies(); };\n"
            "          document.head.appendChild(s);\n"
            "        };\n"
            "        const read = () => { try { return localStorage.getItem(STORAGE_KEY); } catch { return null; } };\n"
            "        const write = (v) => { try { localStorage.setItem(STORAGE_KEY, v); } catch {} };\n"
            "        const clearCookies = () => {\n"
            "          for (const c of document.cookie.split(';')) {\n"
            "            const n = c.split('=')[0].trim();\n"
            "            if (n === '_ga' || n.startsWith('_ga_')) {\n"
            "              for (const d of ['', '; domain=' + location.hostname, '; domain=.' + location.hostname]) {\n"
            "                document.cookie = n + '=; max-age=0; path=/' + d;\n"
            "              }\n"
            "            }\n"
            "          }\n"
            "        };\n"
            "        const banner = document.getElementById('analytics-consent');\n"
            "        const apply = (choice) => {\n"
            "          if (choice === 'granted') {\n"
            "            window.gtag = gtag;\n"
            "            gtag('consent', 'update', { analytics_storage: 'granted' });\n"
            "            load();\n"
            "          } else {\n"
            "            if (loaded) {\n"
            "              gtag('consent', 'update', { analytics_storage: 'denied' });\n"
            "              delete window.gtag;\n"
            "            }\n"
            "            clearCookies();\n"
            "          }\n"
            "        };\n"
            "        const saved = read();\n"
            "        if (saved === 'granted' || saved === 'denied') apply(saved);\n"
            "        else if (banner) banner.hidden = false;\n"
            "        let opener = null;\n"
            "        const closeBanner = () => {\n"
            "          if (!banner) return;\n"
            "          banner.hidden = true;\n"
            "          if (opener instanceof HTMLElement && !opener.hidden) {\n"
            "            opener.focus();\n"
            "          } else if (document.activeElement instanceof HTMLElement && banner.contains(document.activeElement)) {\n"
            "            document.activeElement.blur();\n"
            "          }\n"
            "          opener = null;\n"
            "        };\n"
            "        if (banner) {\n"
            "          banner.addEventListener('click', (event) => {\n"
            "            const t = event.target instanceof Element ? event.target.closest('[data-consent]') : null;\n"
            "            const choice = t && t.getAttribute('data-consent');\n"
            "            if (!choice) return;\n"
            "            write(choice);\n"
            "            apply(choice);\n"
            "            closeBanner();\n"
            "          });\n"
            "          banner.addEventListener('keydown', (event) => {\n"
            "            if (event.key === 'Escape') closeBanner();\n"
            "          });\n"
            "        }\n"
            "        for (const button of document.querySelectorAll('[data-analytics-settings]')) {\n"
            "          button.hidden = false;\n"
            "          button.addEventListener('click', () => {\n"
            "            if (!banner) return;\n"
            "            opener = button;\n"
            "            banner.hidden = false;\n"
            "            const first = banner.querySelector('[data-consent]');\n"
            "            if (first instanceof HTMLElement) first.focus();\n"
            "          });\n"
            "        }\n"
            "      })();\n"
            "    </script>\n"
        )

    require((target / "app.html").is_file(), "missing app.html; run the prerenderer on the publish output first")
    pages = sorted(target.rglob("*.html"))
    for page in pages:
        text = page.read_text(encoding="utf-8")
        text, count = re.subn(r'<base href="/" />', f'<base href="{args.base}" />', text)
        require(count == 1, f'expected exactly one <base href="/" /> in {page.relative_to(target)}')
        if ga_style:
            text, head_count = re.subn(r"</head>", lambda _: f"{ga_style}</head>", text, count=1)
            require(head_count == 1, f"expected </head> in {page.relative_to(target)}")
            text, body_count = re.subn(r"</body>", lambda _: f"{ga_body}</body>", text, count=1)
            require(body_count == 1, f"expected </body> in {page.relative_to(target)}")
        page.write_text(text, encoding="utf-8")
    require(len(pages) > 100, f"expected a prerendered page per route, found {len(pages)} pages")

    html = (target / "index.html").read_text(encoding="utf-8")

    scripts = re.findall(r'<script src="([^"]+)"', html)
    require(any(re.fullmatch(r"_framework/blazor\.webassembly\.[a-z0-9]+\.js", src) for src in scripts), "boot script is not fingerprinted")
    for src in scripts + re.findall(r'<link rel="stylesheet" href="([^"]+)"', html):
        if src.startswith(("http://", "https://")):
            continue
        require((target / src).is_file(), f"index.html references missing {src}")
    require(any((target / "_framework").glob("dotnet.*.js")), "missing .NET runtime loader")
    worker = (target / "service-worker.js").read_text(encoding="utf-8") if (target / "service-worker.js").is_file() else ""
    require("assetsManifest" in worker and (target / "service-worker-assets.js").is_file(), "missing the published service worker or its asset manifest")
    require(any((target / "_framework").glob("WebClient.Shared.*.wasm")), "missing shared labs assembly")
    files = [path for path in target.rglob("*") if path.is_file()]
    size = sum(path.stat().st_size for path in files) / 1_048_576
    print(f"WebAssembly demo prepared at {target} for {args.base} ({len(pages)} pages, {len(files)} files, {size:.1f} MiB)")


if __name__ == "__main__":
    main()
