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
    ga_snippet = ""
    if re.fullmatch(r"G-[A-Z0-9]+", ga_id):
        ga_snippet = (
            f'    <script async src="https://www.googletagmanager.com/gtag/js?id={ga_id}"></script>\n'
            "    <script>\n"
            "      window.dataLayer = window.dataLayer || [];\n"
            "      function gtag() { dataLayer.push(arguments); }\n"
            "      window.gtag = gtag;\n"
            "      gtag('js', new Date());\n"
            f"      gtag('config', '{ga_id}');\n"
            "    </script>\n"
        )

    require((target / "app.html").is_file(), "missing app.html; run the prerenderer on the publish output first")
    pages = sorted(target.rglob("*.html"))
    for page in pages:
        text = page.read_text(encoding="utf-8")
        text, count = re.subn(r'<base href="/" />', f'<base href="{args.base}" />', text)
        require(count == 1, f'expected exactly one <base href="/" /> in {page.relative_to(target)}')
        if ga_snippet:
            text, ga_count = re.subn(r"</head>", lambda _: f"{ga_snippet}</head>", text, count=1)
            require(ga_count == 1, f"expected </head> in {page.relative_to(target)}")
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
