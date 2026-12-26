"""Generate live public telemetry SVG for @idleLovely profile README.

Queries ONLY public GitHub endpoints (zero private repositories are ever queried or exposed).
"""

from __future__ import annotations

import json
import os
import urllib.request
from datetime import datetime, timezone
from html import escape
from pathlib import Path

OWNER = "idleLovely"
FLAGSHIP_REPO = "uxplay-windows-airplay"
OUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "telemetry.svg"


def fetch_json(url: str) -> dict | list:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "idleLovely-profile-telemetry",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_public_metrics() -> dict[str, str]:
    version = "v2.0.0.1736"
    downloads = "13"
    member_since = "2022"
    stars = "0"

    try:
        user = fetch_json(f"https://api.github.com/users/{OWNER}")
        created = user.get("created_at", "")
        if len(created) >= 4:
            member_since = created[:4]
    except Exception:
        pass

    try:
        releases = fetch_json(f"https://api.github.com/repos/{OWNER}/{FLAGSHIP_REPO}/releases")
        if isinstance(releases, list) and releases:
            version = str(releases[0].get("tag_name") or version)
            total_dl = 0
            for rel in releases:
                for asset in rel.get("assets", []):
                    total_dl += int(asset.get("download_count") or 0)
            downloads = f"{total_dl:,}"
    except Exception:
        pass

    try:
        repo = fetch_json(f"https://api.github.com/repos/{OWNER}/{FLAGSHIP_REPO}")
        stars = f"{int(repo.get('stargazers_count') or 0):,}"
    except Exception:
        pass

    updated = datetime.now(timezone.utc).strftime("%b %Y").upper()
    return {
        "version": version,
        "downloads": downloads,
        "member_since": member_since,
        "stars": stars,
        "updated": updated,
    }


def render_svg(m: dict[str, str]) -> str:
    version = escape(m["version"])
    downloads = escape(m["downloads"])
    member_since = escape(m["member_since"])
    updated = escape(m["updated"])

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 88" width="920" height="88" role="img" aria-label="Live public telemetry for @idleLovely">
  <defs>
    <linearGradient id="tBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#09090D"/>
      <stop offset="50%" stop-color="#0D0A0F"/>
      <stop offset="100%" stop-color="#09090D"/>
    </linearGradient>
    <linearGradient id="tRail" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#E11D48" stop-opacity="0"/>
      <stop offset="25%" stop-color="#E11D48" stop-opacity="0.7"/>
      <stop offset="75%" stop-color="#FF2A4B" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="#E11D48" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="barGrad" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#9F1239"/>
      <stop offset="100%" stop-color="#FF2A4B"/>
    </linearGradient>
    <clipPath id="tClip">
      <rect x="1" y="1" width="918" height="86" rx="13"/>
    </clipPath>
  </defs>

  <style>
    .sans {{ font-family: 'Segoe UI', 'SF Pro Display', system-ui, -apple-system, sans-serif; }}
    .mono {{ font-family: 'Cascadia Code', 'JetBrains Mono', ui-monospace, monospace; }}
    @keyframes eqA {{ 0%, 100% {{ transform: scaleY(0.32); }} 50% {{ transform: scaleY(1); }} }}
    @keyframes eqB {{ 0%, 100% {{ transform: scaleY(0.88); }} 50% {{ transform: scaleY(0.28); }} }}
    @keyframes eqC {{ 0%, 100% {{ transform: scaleY(0.48); }} 50% {{ transform: scaleY(0.95); }} }}
    @keyframes syncDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .b {{ transform-box: fill-box; transform-origin: bottom; }}
    .b1 {{ animation: eqA 1.4s ease-in-out infinite; }}
    .b2 {{ animation: eqB 1.15s ease-in-out infinite 0.1s; }}
    .b3 {{ animation: eqC 1.55s ease-in-out infinite 0.25s; }}
    .b4 {{ animation: eqB 1.25s ease-in-out infinite 0.35s; }}
    .b5 {{ animation: eqA 1.45s ease-in-out infinite 0.2s; }}
    .b6 {{ animation: eqC 1.3s ease-in-out infinite 0.45s; }}
    .b7 {{ animation: eqA 1.6s ease-in-out infinite 0.15s; }}
    .b8 {{ animation: eqB 1.2s ease-in-out infinite 0.4s; }}
    .sd {{ animation: syncDot 2.1s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .b, .sd {{ animation: none; }}
    }}
  </style>

  <rect x="1" y="1" width="918" height="86" rx="13" fill="url(#tBg)" stroke="#1F1F2B" stroke-width="1.2"/>
  <g clip-path="url(#tClip)">
    <rect x="0" y="1" width="920" height="1.6" fill="url(#tRail)"/>
  </g>

  <!-- Col 1: Latest Build -->
  <text x="28" y="31" class="mono" font-size="9.2" font-weight="700" letter-spacing="1.1" fill="#71717A">LATEST BUILD</text>
  <text x="28" y="56" class="mono" font-size="18.5" font-weight="700" fill="#FAFAFA">{version}</text>
  <text x="28" y="72" class="sans" font-size="10.5" fill="#A1A1AA">uxplay-windows-airplay</text>

  <line x1="210" y1="20" x2="210" y2="68" stroke="#1E1E28" stroke-width="1"/>

  <!-- Col 2: Release Downloads -->
  <text x="234" y="31" class="mono" font-size="9.2" font-weight="700" letter-spacing="1.1" fill="#71717A">RELEASE DOWNLOADS</text>
  <text x="234" y="56" class="mono" font-size="18.5" font-weight="700" fill="#FDA4AF">{downloads}</text>
  <text x="234" y="72" class="sans" font-size="10.5" fill="#A1A1AA">Direct Windows ZIP</text>

  <line x1="414" y1="20" x2="414" y2="68" stroke="#1E1E28" stroke-width="1"/>

  <!-- Col 3: Member Since -->
  <text x="438" y="31" class="mono" font-size="9.2" font-weight="700" letter-spacing="1.1" fill="#71717A">ACTIVE SINCE</text>
  <text x="438" y="56" class="mono" font-size="18.5" font-weight="700" fill="#FAFAFA">{member_since}</text>
  <text x="438" y="72" class="sans" font-size="10.5" fill="#A1A1AA">GitHub @idleLovely</text>

  <line x1="588" y1="20" x2="588" y2="68" stroke="#1E1E28" stroke-width="1"/>

  <!-- Col 4: Live Signal & Auto-sync Status -->
  <circle class="sd" cx="614" cy="31" r="3" fill="#FF2A4B"/>
  <text x="625" y="34.2" class="mono" font-size="9.5" font-weight="700" letter-spacing="1" fill="#FB7185">LIVE TELEMETRY // SYNCED</text>
  <text x="611" y="54" class="mono" font-size="10.6" fill="#D4D4D8">AUTO-UPDATED VIA ACTIONS</text>
  <text x="611" y="70" class="mono" font-size="9.2" fill="#71717A">PUBLIC RELEASES ONLY · {updated}</text>

  <!-- Animated Crimson Signal Equalizer -->
  <g transform="translate(828, 25)">
    <rect class="b b1" x="0"  y="0" width="5" height="38" rx="2" fill="url(#barGrad)"/>
    <rect class="b b2" x="9"  y="0" width="5" height="38" rx="2" fill="url(#barGrad)"/>
    <rect class="b b3" x="18" y="0" width="5" height="38" rx="2" fill="url(#barGrad)"/>
    <rect class="b b4" x="27" y="0" width="5" height="38" rx="2" fill="url(#barGrad)"/>
    <rect class="b b5" x="36" y="0" width="5" height="38" rx="2" fill="url(#barGrad)"/>
    <rect class="b b6" x="45" y="0" width="5" height="38" rx="2" fill="url(#barGrad)"/>
    <rect class="b b7" x="54" y="0" width="5" height="38" rx="2" fill="url(#barGrad)"/>
    <rect class="b b8" x="63" y="0" width="5" height="38" rx="2" fill="url(#barGrad)"/>
  </g>
</svg>
"""


def main() -> None:
    metrics = get_public_metrics()
    svg = render_svg(metrics)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(svg, encoding="utf-8", newline="\n")
    print(f"Generated {OUT_PATH} with metrics={metrics}")


if __name__ == "__main__":
    main()
