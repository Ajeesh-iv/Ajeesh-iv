#!/usr/bin/env python3
"""Generate fully animated, snowy, GitHub-safe SVG profile cards for Ajeesh-iv."""

from __future__ import annotations

import base64
import datetime as dt
import html
import json
import math
import os
import random
import re
import urllib.request
from pathlib import Path
from typing import Any

USERNAME = "Ajeesh-iv"
ROOT_DIR = Path(__file__).resolve().parents[2]
ASSETS_DIR = ROOT_DIR / "assets"
AVATAR_PATH = ASSETS_DIR / "avatar.jpg"

FALLBACK_DATA: dict[str, Any] = {
    "name": "Ajeesh I V",
    "login": "Ajeesh-iv",
    "repos": 22,
    "stars": 23,
    "forks": 0,
    "followers": 3,
    "contribs": 79,
    "active_days": 17,
    "longest_streak": 3,
    "current_streak": 1,
    "last_30_days": [
        ("2026-11-21", 0), ("2026-11-22", 0), ("2026-11-23", 0), ("2026-11-24", 0),
        ("2026-11-25", 0), ("2026-11-26", 0), ("2026-11-27", 0), ("2026-11-28", 0),
        ("2026-11-29", 0), ("2026-11-30", 0), ("2026-12-01", 0), ("2026-12-02", 0),
        ("2026-12-03", 0), ("2026-12-04", 2), ("2026-12-05", 0), ("2026-12-06", 0),
        ("2026-12-07", 0), ("2026-12-08", 0), ("2026-12-09", 4), ("2026-12-10", 0),
        ("2026-12-11", 4), ("2026-12-12", 0), ("2026-12-13", 0), ("2026-12-14", 0),
        ("2026-12-15", 4), ("2026-12-16", 2), ("2026-12-17", 0), ("2026-12-18", 1),
        ("2026-12-19", 1), ("2026-12-20", 2),
    ],
    "top_langs": [
        ("Kotlin", 48.8, "#a78bfa"),
        ("TypeScript", 22.0, "#38bdf8"),
        ("HTML", 13.3, "#fb7185"),
        ("JavaScript", 10.6, "#fbbf24"),
        ("CSS", 4.2, "#2dd4bf"),
        ("Python", 1.1, "#4ade80"),
    ],
    "recent_repos": [
        {"name": "Ajeesh-iv", "lang": "SVG / Actions", "pushed": "Today", "desc": "Animated Winter Profile"},
        {"name": "typing-game-", "lang": "TypeScript", "pushed": "Dec 15", "desc": "Interactive typing speed app"},
        {"name": "amal-reminder-agent", "lang": "Python", "pushed": "Dec 11", "desc": "Smart ERP task agent"},
    ],
    "updated_utc": "Dec 20 UTC",
}

LANG_COLORS = {
    "Kotlin": "#a78bfa",
    "TypeScript": "#38bdf8",
    "HTML": "#fb7185",
    "JavaScript": "#fbbf24",
    "CSS": "#2dd4bf",
    "Python": "#4ade80",
}


def fetch_json(url: str) -> Any:
    headers = {
        "User-Agent": "Ajeesh-Profile-Generator/1.0",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=12) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=12) as resp:
        return resp.read().decode("utf-8", errors="replace")


def fetch_live_github_data() -> dict[str, Any]:
    data = json.loads(json.dumps(FALLBACK_DATA))
    data["updated_utc"] = dt.datetime.now(dt.timezone.utc).strftime("%b %d, %H:%M UTC")
    try:
        user = fetch_json(f"https://api.github.com/users/{USERNAME}")
        repos = fetch_json(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=pushed")
        data["name"] = user.get("name") or data["name"]
        data["login"] = user.get("login") or data["login"]
        data["repos"] = int(user.get("public_repos", len(repos)))
        data["followers"] = int(user.get("followers", data["followers"]))
        data["stars"] = sum(int(r.get("stargazers_count", 0)) for r in repos)
        data["forks"] = sum(int(r.get("forks_count", 0)) for r in repos)

        recent = []
        for r in repos[:5]:
            pushed_raw = (r.get("pushed_at") or "")[:10]
            try:
                pdate = dt.datetime.strptime(pushed_raw, "%Y-%m-%d").strftime("%b %d")
            except ValueError:
                pdate = pushed_raw or "Recent"
            recent.append(
                {
                    "name": r.get("name", "repo"),
                    "lang": r.get("language") or "Workflow",
                    "pushed": pdate,
                    "desc": (r.get("description") or "Active repository build")[:34],
                }
            )
            if len(recent) == 3:
                break
        if recent:
            data["recent_repos"] = recent

        lang_bytes: dict[str, int] = {}
        own_repos = [r for r in repos if not r.get("fork") and r.get("languages_url")]
        lang_ok = 0
        for r in own_repos:
            try:
                langs = fetch_json(r["languages_url"])
                lang_ok += 1
                for k, v in langs.items():
                    lang_bytes[k] = lang_bytes.get(k, 0) + int(v)
            except Exception:
                continue
        total_bytes = sum(lang_bytes.values())
        if total_bytes > 0 and lang_ok >= max(5, len(own_repos) // 2):
            palette = ["#a78bfa", "#38bdf8", "#fb7185", "#fbbf24", "#2dd4bf", "#4ade80"]
            top = sorted(lang_bytes.items(), key=lambda item: -item[1])[:6]
            data["top_langs"] = [
                (
                    name,
                    round((val / total_bytes) * 100, 1),
                    LANG_COLORS.get(name, palette[idx % len(palette)]),
                )
                for idx, (name, val) in enumerate(top)
            ]
    except Exception as exc:
        print(f"[warn] GitHub API fallback used: {exc}")

    try:
        cal_html = fetch_text(f"https://github.com/users/{USERNAME}/contributions")
        id_to_count: dict[str, int] = {}
        for tid, tip in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]+)</tool-tip>', cal_html):
            m = re.match(r"(\d+)\s+contribution", tip.strip())
            id_to_count[tid] = int(m.group(1)) if m else 0

        days: list[tuple[str, int]] = []
        for td in re.findall(r'<td[^>]*class="ContributionCalendar-day"[^>]*>', cal_html):
            dm = re.search(r'data-date="([^"]+)"', td)
            im = re.search(r'id="([^"]+)"', td)
            if dm and im:
                days.append((dm.group(1), id_to_count.get(im.group(1), 0)))
        if days:
            days.sort(key=lambda item: item[0])
            data["contribs"] = sum(c for _, c in days)
            data["active_days"] = sum(1 for _, c in days if c > 0)
            longest, temp, cur = 0, 0, 0
            for _, cnt in days:
                if cnt > 0:
                    temp += 1
                    longest = max(longest, temp)
                else:
                    temp = 0
            last_date = days[-1][0]
            for d_str, cnt in reversed(days):
                if cnt > 0:
                    cur += 1
                elif d_str == last_date:
                    continue
                else:
                    break
            data["longest_streak"] = longest
            data["current_streak"] = cur
            data["last_30_days"] = days[-30:]
    except Exception as exc:
        print(f"[warn] Contribution calendar fallback used: {exc}")

    return data


def esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def clip_text(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def get_avatar_data_uri() -> str:
    if AVATAR_PATH.exists():
        raw = AVATAR_PATH.read_bytes()
        b64 = base64.b64encode(raw).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"
    return ""


def snow_shared_defs(w: int, h: int, clip_id: str = "cardClip", rx: int = 16) -> str:
    return f"""
    <clipPath id="{clip_id}">
      <rect x="0" y="0" width="{w}" height="{h}" rx="{rx}"/>
    </clipPath>
    <linearGradient id="arcticBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070b14"/>
      <stop offset="55%" stop-color="#0d1526"/>
      <stop offset="100%" stop-color="#0a1220"/>
    </linearGradient>
    <linearGradient id="iceBorder" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7dd3fc" stop-opacity="0.6"/>
      <stop offset="50%" stop-color="#a78bfa" stop-opacity="0.4"/>
      <stop offset="100%" stop-color="#e0f2fe" stop-opacity="0.6"/>
    </linearGradient>
    <linearGradient id="snowCapGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="65%" stop-color="#e0f2fe"/>
      <stop offset="100%" stop-color="#93c5fd" stop-opacity="0.88"/>
    </linearGradient>
    <linearGradient id="snowBankGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="55%" stop-color="#e0f2fe"/>
      <stop offset="100%" stop-color="#7dd3fc" stop-opacity="0.84"/>
    </linearGradient>
    <radialGradient id="flakeGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.96"/>
      <stop offset="55%" stop-color="#bae6fd" stop-opacity="0.58"/>
      <stop offset="100%" stop-color="#7dd3fc" stop-opacity="0"/>
    </radialGradient>"""


def snow_shared_css(h: int) -> str:
    travel = h + 30
    mid = travel // 2
    return f"""
    @keyframes snowFallA {{
      0%   {{ transform: translate(0px, -18px); opacity: 0; }}
      10%  {{ opacity: 0.95; }}
      50%  {{ transform: translate(13px, {mid}px); opacity: 0.9; }}
      90%  {{ opacity: 0.92; }}
      100% {{ transform: translate(-8px, {travel}px); opacity: 0; }}
    }}
    @keyframes snowFallB {{
      0%   {{ transform: translate(0px, -18px); opacity: 0; }}
      12%  {{ opacity: 0.85; }}
      50%  {{ transform: translate(-14px, {mid}px); opacity: 0.78; }}
      88%  {{ opacity: 0.82; }}
      100% {{ transform: translate(9px, {travel}px); opacity: 0; }}
    }}
    @keyframes crystalSpin {{
      from {{ transform: rotate(0deg); }}
      to   {{ transform: rotate(360deg); }}
    }}
    @keyframes frostTwinkle {{
      0%, 100% {{ opacity: 0.3; transform: scale(0.75); }}
      50%      {{ opacity: 1; transform: scale(1.2); }}
    }}
    .sf-a {{ animation: snowFallA var(--d, 8s) linear var(--dl, 0s) infinite; }}
    .sf-b {{ animation: snowFallB var(--d, 10s) linear var(--dl, 0s) infinite; }}
    .sf-spin {{ animation: crystalSpin 7s linear infinite; transform-origin: 0px 0px; }}
    .twinkle {{ animation: frostTwinkle 2.8s ease-in-out var(--dl, 0s) infinite; transform-box: fill-box; transform-origin: center; }}"""


def falling_snow_layer(w: int, h: int, seed: int, count: int = 28) -> str:
    rng = random.Random(seed)
    parts: list[str] = ['<g class="falling-snow" pointer-events="none">']
    for i in range(count):
        x = rng.randint(14, max(15, w - 14))
        dur = rng.uniform(5.2, 11.0)
        delay = -rng.uniform(0.0, dur)
        cls = "sf-a" if i % 2 == 0 else "sf-b"
        if i % 5 == 0:
            s = rng.uniform(3.0, 4.4)
            parts.append(
                f'<g class="{cls}" style="--d:{dur:.2f}s;--dl:{delay:.2f}s;" opacity="0.72">'
                f'<g transform="translate({x},0)">'
                f'<g class="sf-spin">'
                f'<path d="M0,{-s:.1f} L0,{s:.1f} M{-s*0.86:.1f},{-s*0.5:.1f} L{s*0.86:.1f},{s*0.5:.1f} '
                f'M{-s*0.86:.1f},{s*0.5:.1f} L{s*0.86:.1f},{-s*0.5:.1f}" '
                f'stroke="#e0f2fe" stroke-width="1.15" stroke-linecap="round"/>'
                f'</g></g></g>'
            )
        elif i % 3 == 0:
            r = rng.uniform(2.2, 3.4)
            parts.append(
                f'<g class="{cls}" style="--d:{dur:.2f}s;--dl:{delay:.2f}s;" opacity="0.76">'
                f'<circle cx="{x}" cy="0" r="{r + 2.0:.1f}" fill="url(#flakeGlow)"/>'
                f'<circle cx="{x}" cy="0" r="{r * 0.62:.1f}" fill="#ffffff" opacity="0.88"/>'
                f'</g>'
            )
        else:
            r = rng.uniform(1.2, 2.2)
            op = rng.uniform(0.42, 0.78)
            parts.append(
                f'<g class="{cls}" style="--d:{dur:.2f}s;--dl:{delay:.2f}s;">'
                f'<circle cx="{x}" cy="0" r="{r:.1f}" fill="#f0f9ff" opacity="{op:.2f}"/>'
                f'</g>'
            )
    parts.append("</g>")
    return "\n  ".join(parts)


def corner_snow_layer(w: int, h: int, scale: float = 1.0) -> str:
    """Render soft drifted snow caps, icicles, and sparkles in all 4 corners."""
    s = scale
    top_cap = (
        '<path d="M 0,40 C 7,28 15,20 26,16 C 38,12 52,16 66,9 C 77,4 85,0 94,0 L 0,0 Z" '
        'fill="#7dd3fc" opacity="0.3"/>'
        '<path d="M 0,34 C 6,23 14,16 24,13 C 36,9 49,13 62,7 C 71,3 79,0 87,0 L 0,0 Z" '
        'fill="url(#snowCapGrad)"/>'
        '<path d="M 12,17 C 13,26 16,26 17,15 Z" fill="#e0f2fe" opacity="0.92"/>'
        '<path d="M 35,11 C 36,22 39,22 40,11 Z" fill="#bae6fd" opacity="0.88"/>'
        '<path d="M 55,8 C 56,16 58,16 59,7 Z" fill="#e0f2fe" opacity="0.82"/>'
        '<circle cx="22" cy="7" r="1.5" fill="#ffffff"/>'
        '<path class="twinkle" style="--dl:-0.4s" d="M 46,5 L 46,11 M 43,8 L 49,8" stroke="#ffffff" stroke-width="1.2" stroke-linecap="round"/>'
    )
    bottom_bank = (
        '<path d="M 0,-36 C 9,-24 21,-17 36,-14 C 52,-11 66,-14 82,-6 C 91,-2 98,0 106,0 L 0,0 Z" '
        'fill="#38bdf8" opacity="0.28"/>'
        '<path d="M 0,-29 C 8,-19 20,-13 33,-10 C 48,-7 62,-10 77,-3 C 84,-1 91,0 97,0 L 0,0 Z" '
        'fill="url(#snowBankGrad)"/>'
        '<path d="M 5,-20 C 16,-14 28,-11 41,-9" stroke="#ffffff" stroke-width="1.7" stroke-linecap="round" fill="none" opacity="0.88"/>'
        '<circle cx="104" cy="-3" r="1.8" fill="#e0f2fe" opacity="0.88"/>'
        '<circle cx="111" cy="-2" r="1.2" fill="#ffffff" opacity="0.78"/>'
        '<path class="twinkle" style="--dl:-1.6s" d="M 18,-6 L 18,-12 M 15,-9 L 21,-9" stroke="#ffffff" stroke-width="1.2" stroke-linecap="round"/>'
    )
    return f"""
  <g class="corner-snow" pointer-events="none">
    <g transform="translate(0,0) scale({s:.2f})">{top_cap}</g>
    <g transform="translate({w},0) scale({-s:.2f},{s:.2f})">{top_cap}</g>
    <g transform="translate(0,{h}) scale({s:.2f})">{bottom_bank}</g>
    <g transform="translate({w},{h}) scale({-s:.2f},{s:.2f})">{bottom_bank}</g>
  </g>"""


def build_hero_banner(data: dict[str, Any]) -> str:
    w, h = 900, 250
    css = snow_shared_css(h) + """
    @keyframes auroraShift {
      0%, 100% { transform: translateX(0px) scaleY(1); opacity: 0.72; }
      50%      { transform: translateX(-28px) scaleY(1.08); opacity: 0.96; }
    }
    @keyframes waveCrystal {
      0%, 100% { transform: rotate(0deg) scale(1); }
      25%      { transform: rotate(15deg) scale(1.08); }
      50%      { transform: rotate(-10deg) scale(1); }
      75%      { transform: rotate(12deg) scale(1.06); }
    }
    @keyframes caretBlink {
      0%, 49%  { opacity: 1; }
      50%, 100% { opacity: 0; }
    }
    @keyframes badgeFloat {
      0%, 100% { transform: translateY(0px); }
      50%      { transform: translateY(-3px); }
    }
    .aurora-1 { animation: auroraShift 9s ease-in-out infinite; }
    .aurora-2 { animation: auroraShift 12s ease-in-out -4s infinite reverse; }
    .wave-emblem { animation: waveCrystal 2.8s ease-in-out infinite; transform-origin: 0px 0px; }
    .caret { animation: caretBlink 1.1s steps(1) infinite; }
    .anim-float { animation: badgeFloat 4s ease-in-out infinite; }"""

    stars = []
    rng = random.Random(2026)
    for _ in range(30):
        sx = rng.randint(25, w - 25)
        sy = rng.randint(18, h - 55)
        sr = rng.uniform(0.9, 1.8)
        dl = -rng.uniform(0.0, 2.8)
        stars.append(
            f'<circle cx="{sx}" cy="{sy}" r="{sr:.1f}" fill="#e0f2fe" class="twinkle" style="--dl:{dl:.2f}s"/>'
        )

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    {snow_shared_defs(w, h, "heroClip", 18)}
    <linearGradient id="auroraA" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0"/>
      <stop offset="30%" stop-color="#38bdf8" stop-opacity="0.34"/>
      <stop offset="65%" stop-color="#a78bfa" stop-opacity="0.36"/>
      <stop offset="100%" stop-color="#f472b6" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="auroraB" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#2dd4bf" stop-opacity="0"/>
      <stop offset="45%" stop-color="#2dd4bf" stop-opacity="0.26"/>
      <stop offset="80%" stop-color="#7dd3fc" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="heroTitleGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="55%" stop-color="#bae6fd"/>
      <stop offset="100%" stop-color="#c4b5fd"/>
    </linearGradient>
  </defs>
  <style>{css}</style>

  <g clip-path="url(#heroClip)">
    <rect width="{w}" height="{h}" fill="url(#arcticBg)"/>
    <path class="aurora-1" d="M -40,68 Q 180,15 390,72 T 780,45 T 960,65 L 960,0 L -40,0 Z" fill="url(#auroraA)"/>
    <path class="aurora-2" d="M -20,92 Q 240,38 480,88 T 940,58 L 940,0 L -20,0 Z" fill="url(#auroraB)"/>
    {''.join(stars)}

    <path d="M 0,218 Q 190,192 410,216 T 900,204 L 900,250 L 0,250 Z" fill="#111c33" opacity="0.85"/>
    <path d="M 0,232 Q 270,212 540,234 T 900,224 L 900,250 L 0,250 Z" fill="#162440" opacity="0.92"/>

    <!-- Winter Edition Pill -->
    <g class="anim-float">
      <rect x="312" y="34" width="276" height="28" rx="14" fill="#132038" stroke="#38bdf8" stroke-opacity="0.6" stroke-width="1"/>
      <circle cx="332" cy="48" r="4" fill="#4ade80"/>
      <text x="458" y="52" text-anchor="middle" fill="#bae6fd" font-family="'Fira Code', monospace" font-size="11.5" font-weight="600">WINTER 2026 • INTERACTIVE PROFILE</text>
    </g>

    <!-- Main Greeting + Animated Vector Snowflake Emblem -->
    <text x="428" y="118" text-anchor="middle" fill="url(#heroTitleGrad)" font-family="'Segoe UI', -apple-system, sans-serif" font-size="44" font-weight="800" letter-spacing="-0.5">Hi there, I'm Ajeesh</text>
    <g transform="translate(662, 102)">
      <g class="wave-emblem">
        <circle cx="0" cy="0" r="17" fill="#172554" stroke="#7dd3fc" stroke-width="1.5"/>
        <path d="M 0,-11 L 0,11 M -9.5,-5.5 L 9.5,5.5 M -9.5,5.5 L 9.5,-5.5" stroke="#e0f2fe" stroke-width="2" stroke-linecap="round"/>
        <circle cx="0" cy="0" r="3" fill="#a78bfa"/>
      </g>
    </g>

    <!-- Subtitle + Cleanly Spaced Caret -->
    <text x="444" y="156" text-anchor="middle" fill="#cbd5e1" font-family="'Segoe UI', -apple-system, sans-serif" font-size="16" font-weight="500">Building modern applications, AI agents &amp; interactive web experiences</text>
    <rect x="706" y="142" width="8" height="16" rx="2" fill="#7dd3fc" class="caret"/>

    <!-- Wide Telemetry Strip -->
    <rect x="170" y="182" width="560" height="34" rx="10" fill="#0f172a" fill-opacity="0.9" stroke="#334155" stroke-width="1"/>
    <text x="258" y="203" text-anchor="middle" fill="#7dd3fc" font-family="'Fira Code', monospace" font-size="12">{data['repos']} Public Repos</text>
    <circle cx="348" cy="199" r="2.2" fill="#475569"/>
    <text x="440" y="203" text-anchor="middle" fill="#c4b5fd" font-family="'Fira Code', monospace" font-size="12">{data['contribs']} Contributions</text>
    <circle cx="532" cy="199" r="2.2" fill="#475569"/>
    <text x="628" y="203" text-anchor="middle" fill="#4ade80" font-family="'Fira Code', monospace" font-size="12">Nagercoil • Open to Build</text>

    {falling_snow_layer(w, h, seed=101, count=36)}
    {corner_snow_layer(w, h, scale=1.08)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="18" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def build_snow_divider(seed: int = 77) -> str:
    w, h = 900, 32
    css = snow_shared_css(h) + """
    @keyframes beamSlide {
      0%   { transform: translateX(-260px); }
      100% { transform: translateX(960px); }
    }
    .beam { animation: beamSlide 5.5s linear infinite; }"""
    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    {snow_shared_defs(w, h, "divClip", 12)}
    <linearGradient id="divLine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.1"/>
      <stop offset="50%" stop-color="#7dd3fc" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="#a78bfa" stop-opacity="0.1"/>
    </linearGradient>
    <linearGradient id="divBeam" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#e0f2fe" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>{css}</style>
  <g clip-path="url(#divClip)">
    <rect width="{w}" height="{h}" fill="#080d18" rx="12"/>
    <rect x="60" y="15" width="780" height="2" rx="1" fill="url(#divLine)"/>
    <rect class="beam" x="0" y="14" width="190" height="4" rx="2" fill="url(#divBeam)"/>
    <circle cx="450" cy="16" r="4" fill="#7dd3fc" class="twinkle"/>
    {falling_snow_layer(w, h, seed=seed, count=12)}
    {corner_snow_layer(w, h, scale=0.48)}
  </g>
</svg>"""


def build_card_interfaces() -> str:
    w, h = 438, 240
    css = snow_shared_css(h) + """
    @keyframes barGrowA { 0%, 100% { transform: scaleY(0.45); } 50% { transform: scaleY(1); } }
    @keyframes barGrowB { 0%, 100% { transform: scaleY(0.95); } 50% { transform: scaleY(0.5); } }
    @keyframes cursorGlide {
      0%, 100% { transform: translate(0px, 0px); }
      35%      { transform: translate(48px, -18px); }
      70%      { transform: translate(-22px, -8px); }
    }
    @keyframes uiScan {
      0%   { transform: translateX(-160px); }
      100% { transform: translateX(380px); }
    }
    .bar-a { animation: barGrowA 2.4s ease-in-out infinite; }
    .bar-b { animation: barGrowB 2.8s ease-in-out infinite; }
    .cursor-ptr { animation: cursorGlide 5s ease-in-out infinite; }
    .ui-scan { animation: uiScan 4.2s linear infinite; }"""

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    {snow_shared_defs(w, h, "ifaceClip", 16)}
    <linearGradient id="uiBarGrad" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#a78bfa"/>
    </linearGradient>
    <linearGradient id="sheenUi" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#bae6fd" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>{css}</style>
  <g clip-path="url(#ifaceClip)">
    <rect width="{w}" height="{h}" fill="url(#arcticBg)"/>
    <text x="219" y="34" text-anchor="middle" fill="#7dd3fc" font-family="'Segoe UI', sans-serif" font-size="16" font-weight="700">Interfaces people remember</text>

    <rect x="44" y="50" width="350" height="128" rx="12" fill="#111a2e" stroke="#253554" stroke-width="1.2"/>
    <circle cx="62" cy="64" r="4" fill="#fb7185"/>
    <circle cx="75" cy="64" r="4" fill="#fbbf24"/>
    <circle cx="88" cy="64" r="4" fill="#4ade80"/>
    <rect x="110" y="59" width="160" height="10" rx="5" fill="#1e293b"/>
    <rect x="330" y="58" width="50" height="12" rx="6" fill="#0ea5e9" fill-opacity="0.25" stroke="#38bdf8" stroke-opacity="0.5"/>
    <text x="355" y="67" text-anchor="middle" fill="#7dd3fc" font-family="monospace" font-size="8">LIVE UI</text>

    <rect x="58" y="80" width="150" height="84" rx="8" fill="#090f1d" stroke="#1e293b"/>
    <rect x="70" y="94" width="70" height="6" rx="3" fill="#38bdf8" opacity="0.85"/>
    <rect x="70" y="107" width="112" height="6" rx="3" fill="#a78bfa" opacity="0.65"/>
    <rect x="82" y="120" width="90" height="6" rx="3" fill="#2dd4bf" opacity="0.7"/>
    <rect x="82" y="133" width="64" height="6" rx="3" fill="#f472b6" opacity="0.7"/>
    <rect x="70" y="146" width="102" height="6" rx="3" fill="#64748b" opacity="0.55"/>

    <rect x="220" y="80" width="160" height="84" rx="8" fill="#090f1d" stroke="#1e293b"/>
    <g transform="translate(238, 152)"><rect class="bar-a" x="0" y="-44" width="14" height="44" rx="4" fill="url(#uiBarGrad)"/></g>
    <g transform="translate(260, 152)"><rect class="bar-b" x="0" y="-56" width="14" height="56" rx="4" fill="url(#uiBarGrad)"/></g>
    <g transform="translate(282, 152)"><rect class="bar-a" style="animation-delay:-0.8s" x="0" y="-38" width="14" height="38" rx="4" fill="url(#uiBarGrad)"/></g>
    <g transform="translate(304, 152)"><rect class="bar-b" style="animation-delay:-1.2s" x="0" y="-52" width="14" height="52" rx="4" fill="url(#uiBarGrad)"/></g>
    <g transform="translate(326, 152)"><rect class="bar-a" style="animation-delay:-1.6s" x="0" y="-46" width="14" height="46" rx="4" fill="url(#uiBarGrad)"/></g>
    <g transform="translate(348, 152)"><rect class="bar-b" style="animation-delay:-0.5s" x="0" y="-32" width="14" height="32" rx="4" fill="url(#uiBarGrad)"/></g>

    <rect class="ui-scan" x="0" y="50" width="90" height="128" fill="url(#sheenUi)"/>
    <g class="cursor-ptr" transform="translate(270, 128)">
      <path d="M0,0 L0,16 L4,12 L8,19 L11,17 L7,10 L13,10 Z" fill="#ffffff" stroke="#0f172a" stroke-width="1"/>
    </g>

    <text x="219" y="198" text-anchor="middle" fill="#cbd5e1" font-family="'Segoe UI', sans-serif" font-size="11.5">Crafting responsive, pixel-accurate web applications</text>
    <text x="219" y="214" text-anchor="middle" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11.5">and fluid 60fps micro-interactions. ↗ Visit portfolio</text>

    {falling_snow_layer(w, h, seed=202, count=22)}
    {corner_snow_layer(w, h, scale=0.84)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def build_card_mindset() -> str:
    w, h = 438, 240
    css = snow_shared_css(h) + """
    @keyframes coreBreath {
      0%, 100% { transform: scale(1); opacity: 0.85; }
      50%      { transform: scale(1.16); opacity: 1; }
    }
    @keyframes ringDash {
      from { stroke-dashoffset: 0; }
      to   { stroke-dashoffset: -120; }
    }
    .core-orb { animation: coreBreath 3.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
    .ring-dash { animation: ringDash 7s linear infinite; }"""

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    {snow_shared_defs(w, h, "mindClip", 16)}
    <radialGradient id="mindGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#a78bfa" stop-opacity="0.5"/>
      <stop offset="65%" stop-color="#38bdf8" stop-opacity="0.15"/>
      <stop offset="100%" stop-color="#0a1220" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>{css}</style>
  <g clip-path="url(#mindClip)">
    <rect width="{w}" height="{h}" fill="url(#arcticBg)"/>
    <text x="219" y="34" text-anchor="middle" fill="#c4b5fd" font-family="'Segoe UI', sans-serif" font-size="16" font-weight="700">Healthy body, curious mind</text>

    <rect x="44" y="50" width="350" height="128" rx="12" fill="#111a2e" stroke="#253554" stroke-width="1.2"/>
    <circle cx="219" cy="114" r="64" fill="url(#mindGlow)"/>

    <path id="sigPath1" d="M 88,92 Q 154,68 219,114 T 350,92" stroke="#38bdf8" stroke-opacity="0.4" stroke-width="1.6" fill="none"/>
    <path id="sigPath2" d="M 88,136 Q 154,160 219,114 T 350,136" stroke="#a78bfa" stroke-opacity="0.4" stroke-width="1.6" fill="none"/>
    <circle cx="219" cy="114" r="38" stroke="#7dd3fc" stroke-opacity="0.35" stroke-dasharray="6 6" stroke-width="1.4" class="ring-dash"/>

    <circle r="4" fill="#7dd3fc">
      <animateMotion dur="3.1s" repeatCount="indefinite"><mpath href="#sigPath1"/></animateMotion>
    </circle>
    <circle r="4" fill="#f472b6">
      <animateMotion dur="3.7s" begin="-1.4s" repeatCount="indefinite"><mpath href="#sigPath2"/></animateMotion>
    </circle>

    <g>
      <circle cx="88" cy="92" r="14" fill="#0f172a" stroke="#38bdf8" stroke-width="1.5"/>
      <text x="88" y="96" text-anchor="middle" fill="#bae6fd" font-family="monospace" font-size="9.5">AI</text>
      <circle cx="88" cy="136" r="14" fill="#0f172a" stroke="#a78bfa" stroke-width="1.5"/>
      <text x="88" y="140" text-anchor="middle" fill="#ddd6fe" font-family="monospace" font-size="9.5">UI</text>
      <circle cx="350" cy="92" r="14" fill="#0f172a" stroke="#2dd4bf" stroke-width="1.5"/>
      <text x="350" y="96" text-anchor="middle" fill="#99f6e4" font-family="monospace" font-size="9.5">API</text>
      <circle cx="350" cy="136" r="14" fill="#0f172a" stroke="#f472b6" stroke-width="1.5"/>
      <text x="350" y="140" text-anchor="middle" fill="#fbcfe8" font-family="monospace" font-size="9.5">OPS</text>
    </g>

    <g class="core-orb">
      <circle cx="219" cy="114" r="22" fill="#172554" stroke="#a78bfa" stroke-width="2"/>
      <text x="219" y="118" text-anchor="middle" fill="#f0f9ff" font-family="monospace" font-size="11" font-weight="700">SYS</text>
    </g>

    <text x="219" y="198" text-anchor="middle" fill="#cbd5e1" font-family="'Segoe UI', sans-serif" font-size="11.5">Continuous exploration, scalable system designs,</text>
    <text x="219" y="214" text-anchor="middle" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11.5">disciplined learning &amp; clean problem solving. ↗ View Repos</text>

    {falling_snow_layer(w, h, seed=303, count=22)}
    {corner_snow_layer(w, h, scale=0.84)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def build_tech_orbit() -> str:
    w, h = 900, 275
    css = snow_shared_css(h) + """
    @keyframes spinCw  { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    @keyframes corePulse {
      0%, 100% { transform: scale(1); }
      50%      { transform: scale(1.09); }
    }
    @keyframes pillPulse {
      0%, 100% { stroke-opacity: 0.38; }
      50%      { stroke-opacity: 0.96; }
    }
    .orbit-cw  { animation: spinCw 18s linear infinite; transform-origin: 0px 0px; }
    .core-p    { animation: corePulse 2.8s ease-in-out infinite; transform-origin: 0px 0px; }
    .pill-anim { animation: pillPulse 3.6s ease-in-out var(--dl, 0s) infinite; }"""

    # Vector section icons instead of emojis
    icon_bolt = '<path d="M 6,0 L 1,8 L 5,8 L 4,14 L 10,6 L 6,6 Z" fill="#7dd3fc"/>'
    icon_chip = '<rect x="1" y="2" width="10" height="10" rx="2" stroke="#c4b5fd" stroke-width="1.4" fill="none"/><circle cx="6" cy="7" r="2" fill="#c4b5fd"/>'
    icon_cloud = '<path d="M 3,11 H 10 A 2.5,2.5 0 0,0 10,6 A 3.5,3.5 0 0,0 3.3,5.5 A 2.5,2.5 0 0,0 3,11 Z" fill="#5eead4"/>'

    groups = [
        (icon_bolt, "CORE FRONTEND & UI", 46, "#7dd3fc", [
            ("React.js", "#38bdf8"), ("Next.js", "#7dd3fc"), ("TypeScript", "#60a5fa"), ("Three.js", "#a78bfa"),
        ]),
        (icon_chip, "AI, MOBILE & LANGUAGES", 122, "#c4b5fd", [
            ("Kotlin", "#a78bfa"), ("Python", "#4ade80"), ("AI Prompts", "#f472b6"), ("HTML / CSS", "#fb7185"),
        ]),
        (icon_cloud, "BACKEND, CLOUD & WORKFLOW", 198, "#5eead4", [
            ("Node.js", "#4ade80"), ("PostgreSQL", "#38bdf8"), ("Git / Actions", "#fbbf24"), ("Docker", "#2dd4bf"),
        ]),
    ]

    pills_svg: list[str] = []
    idx = 0
    for icon, title, y, tcolor, items in groups:
        pills_svg.append(
            f'<g transform="translate(390, {y-11})">{icon}</g>'
            f'<text x="408" y="{y}" fill="{tcolor}" font-family="\'Segoe UI\', sans-serif" font-size="12.5" font-weight="700" letter-spacing="0.4">{esc(title)}</text>'
        )
        x = 390
        for label, accent in items:
            pw = max(88, len(label) * 7 + 26)
            dl = -0.35 * idx
            pills_svg.append(
                f'<rect class="pill-anim" style="--dl:{dl:.2f}s" x="{x}" y="{y+10}" width="{pw}" height="28" rx="8" '
                f'fill="#131c2e" stroke="{accent}" stroke-width="1.2"/>'
                f'<circle cx="{x+13}" cy="{y+24}" r="3.2" fill="{accent}"/>'
                f'<text x="{x+23}" y="{y+28}" fill="#f1f5f9" font-family="\'Segoe UI\', sans-serif" font-size="11.5" font-weight="600">{esc(label)}</text>'
            )
            x += pw + 10
            idx += 1

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    {snow_shared_defs(w, h, "orbitClip", 16)}
    <radialGradient id="orbitGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.38"/>
      <stop offset="55%" stop-color="#a78bfa" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#090f1d" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ringGradA" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7dd3fc"/>
      <stop offset="50%" stop-color="#a78bfa"/>
      <stop offset="100%" stop-color="#f472b6"/>
    </linearGradient>
  </defs>
  <style>{css}</style>

  <g clip-path="url(#orbitClip)">
    <rect width="{w}" height="{h}" fill="url(#arcticBg)"/>

    <g transform="translate(192, 138)">
      <circle cx="0" cy="0" r="112" fill="url(#orbitGlow)"/>

      <g class="orbit-cw">
        <circle cx="0" cy="0" r="95" stroke="#38bdf8" stroke-opacity="0.25" stroke-width="1.2" stroke-dasharray="4 7"/>
      </g>

      <g transform="rotate(-24)">
        <path id="orbTrack1" d="M -102,0 A 102,34 0 1,0 102,0 A 102,34 0 1,0 -102,0 Z" stroke="url(#ringGradA)" stroke-width="2" fill="none" opacity="0.9"/>
        <circle r="5" fill="#7dd3fc">
          <animateMotion dur="5.5s" repeatCount="indefinite"><mpath href="#orbTrack1"/></animateMotion>
        </circle>
        <circle r="4" fill="#f472b6">
          <animateMotion dur="5.5s" begin="-2.75s" repeatCount="indefinite"><mpath href="#orbTrack1"/></animateMotion>
        </circle>
      </g>

      <g transform="rotate(32)">
        <path id="orbTrack2" d="M -102,0 A 102,34 0 1,0 102,0 A 102,34 0 1,0 -102,0 Z" stroke="url(#ringGradA)" stroke-width="1.8" fill="none" opacity="0.8"/>
        <circle r="4.5" fill="#4ade80">
          <animateMotion dur="7s" repeatCount="indefinite"><mpath href="#orbTrack2"/></animateMotion>
        </circle>
      </g>

      <g transform="rotate(86)">
        <ellipse cx="0" cy="0" rx="85" ry="25" stroke="#7dd3fc" stroke-opacity="0.35" stroke-width="1.2" stroke-dasharray="3 5"/>
      </g>

      <g class="core-p">
        <circle cx="0" cy="0" r="30" fill="#0f172a" stroke="#7dd3fc" stroke-width="2.2"/>
        <circle cx="0" cy="0" r="24" fill="#172554" stroke="#a78bfa" stroke-opacity="0.6" stroke-width="1"/>
        <text x="0" y="6" text-anchor="middle" fill="#e0f2fe" font-family="'Fira Code', monospace" font-size="16" font-weight="700">&lt;/&gt;</text>
      </g>
    </g>

    <line x1="362" y1="36" x2="362" y2="239" stroke="#1e293b" stroke-width="1.5"/>

    {''.join(pills_svg)}

    {falling_snow_layer(w, h, seed=404, count=28)}
    {corner_snow_layer(w, h, scale=1.0)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def build_id_card(data: dict[str, Any], avatar_uri: str) -> str:
    w, h = 900, 315
    css = snow_shared_css(h) + """
    @keyframes ringSpin {
      from { transform: rotate(0deg); }
      to   { transform: rotate(360deg); }
    }
    @keyframes badgeSwing {
      0%, 100% { transform: rotate(-0.8deg); }
      50%      { transform: rotate(0.8deg); }
    }
    @keyframes sheenSweep {
      0%   { transform: translateX(-260px) skewX(-20deg); }
      100% { transform: translateX(340px) skewX(-20deg); }
    }
    @keyframes dotPulse {
      0%, 100% { opacity: 1; transform: scale(1); }
      50%      { opacity: 0.45; transform: scale(1.35); }
    }
    @keyframes barShimmer {
      0%   { transform: translateX(-120px); }
      100% { transform: translateX(520px); }
    }
    .ring-spin { animation: ringSpin 9s linear infinite; transform-origin: 0px 0px; }
    .badge-swing { animation: badgeSwing 5s ease-in-out infinite; transform-origin: 155px 14px; }
    .sheen { animation: sheenSweep 4.8s ease-in-out infinite; }
    .dot-live { animation: dotPulse 1.8s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
    .bar-shimmer { animation: barShimmer 3.2s linear infinite; }"""

    avatar_markup = (
        f'<image href="{avatar_uri}" xlink:href="{avatar_uri}" x="103" y="64" width="104" height="104" preserveAspectRatio="xMidYMid slice"/>'
        if avatar_uri
        else '<circle cx="155" cy="116" r="52" fill="#1e293b"/>'
             '<text x="155" y="124" text-anchor="middle" fill="#7dd3fc" font-size="26" font-weight="700">A</text>'
    )

    skills = [
        ("Frontend, React & Interactive UI", 92, 460, "#7dd3fc", "#a78bfa", 206),
        ("AI Prompts, RAG & Automation", 87, 435, "#a78bfa", "#f472b6", 246),
        ("Kotlin, Node.js & Cloud Systems", 84, 420, "#2dd4bf", "#38bdf8", 286),
    ]
    skill_bars = []
    for label, pct, fill_w, c1, c2, sy in skills:
        gid = f"sk_{sy}"
        cid = f"skc_{sy}"
        skill_bars.append(
            f'<defs>'
            f'<linearGradient id="{gid}" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="{c1}"/><stop offset="100%" stop-color="{c2}"/></linearGradient>'
            f'<clipPath id="{cid}"><rect x="325" y="{sy}" width="{fill_w}" height="8" rx="4"/></clipPath>'
            f'</defs>'
            f'<text x="325" y="{sy-7}" fill="#cbd5e1" font-family="\'Fira Code\', monospace" font-size="11.5">{esc(label)}</text>'
            f'<text x="825" y="{sy-7}" text-anchor="end" fill="{c1}" font-family="\'Fira Code\', monospace" font-size="11.5" font-weight="700">{pct}%</text>'
            f'<rect x="325" y="{sy}" width="500" height="8" rx="4" fill="#1e293b"/>'
            f'<rect x="325" y="{sy}" width="{fill_w}" height="8" rx="4" fill="url(#{gid})"/>'
            f'<g clip-path="url(#{cid})"><rect class="bar-shimmer" x="325" y="{sy}" width="90" height="8" fill="#ffffff" opacity="0.35"/></g>'
        )

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
  <defs>
    {snow_shared_defs(w, h, "idCardClip", 16)}
    <clipPath id="avatarClip">
      <circle cx="155" cy="116" r="50"/>
    </clipPath>
    <clipPath id="innerBadgeClip">
      <rect x="46" y="34" width="218" height="252" rx="14"/>
    </clipPath>
    <linearGradient id="avatarRingGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7dd3fc"/>
      <stop offset="50%" stop-color="#a78bfa"/>
      <stop offset="100%" stop-color="#f472b6"/>
    </linearGradient>
    <linearGradient id="holoSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#e0f2fe" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>{css}</style>

  <g clip-path="url(#idCardClip)">
    <rect width="{w}" height="{h}" fill="url(#arcticBg)"/>

    <g class="badge-swing">
      <line x1="155" y1="0" x2="155" y2="26" stroke="#7dd3fc" stroke-width="5"/>
      <circle cx="155" cy="28" r="8" fill="#0f172a" stroke="#a78bfa" stroke-width="2.5"/>
      <rect x="46" y="34" width="218" height="252" rx="14" fill="#111a2e" stroke="#38bdf8" stroke-opacity="0.55" stroke-dasharray="5 3" stroke-width="1.3"/>

      <g clip-path="url(#innerBadgeClip)">
        <circle cx="155" cy="116" r="62" fill="#38bdf8" fill-opacity="0.12"/>
        <g clip-path="url(#avatarClip)">
          {avatar_markup}
        </g>
        <g transform="translate(155, 116)">
          <circle class="ring-spin" cx="0" cy="0" r="52" stroke="url(#avatarRingGrad)" stroke-width="3" stroke-dasharray="55 18 28 16"/>
        </g>
        <circle cx="155" cy="116" r="50" stroke="#e0f2fe" stroke-opacity="0.45" stroke-width="1"/>

        <text x="155" y="192" text-anchor="middle" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="18" font-weight="800">Ajeesh I V</text>
        <circle cx="77" cy="210" r="3.8" fill="#4ade80" class="dot-live"/>
        <text x="161" y="214" text-anchor="middle" fill="#4ade80" font-family="'Fira Code', monospace" font-size="10.5" font-weight="600">AVAILABLE FOR HIRE</text>
        <text x="155" y="234" text-anchor="middle" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11.5">AI Prompt &amp; Full-Stack Dev</text>
        <rect x="80" y="248" width="150" height="22" rx="11" fill="#0f172a" stroke="#334155"/>
        <text x="155" y="263" text-anchor="middle" fill="#7dd3fc" font-family="'Fira Code', monospace" font-size="10.5">ID • NAGERCOIL • 2026</text>

        <path d="M 46,56 C 53,46 66,42 84,38 L 96,34 L 46,34 Z" fill="url(#snowCapGrad)" opacity="0.92"/>
        <path d="M 264,56 C 257,46 244,42 226,38 L 214,34 L 264,34 Z" fill="url(#snowCapGrad)" opacity="0.92"/>
        <rect class="sheen" x="46" y="34" width="85" height="260" fill="url(#holoSheen)"/>
      </g>
    </g>

    <text x="325" y="50" fill="#7dd3fc" font-family="'Fira Code', monospace" font-size="12.5" font-weight="600">// DEVELOPER OVERVIEW • WINTER 2026</text>
    <text x="325" y="76" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="22" font-weight="800">Profile at a glance</text>

    <rect x="325" y="96" width="156" height="66" rx="12" fill="#131c2e" stroke="#253554" stroke-width="1.2"/>
    <text x="342" y="125" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="17" font-weight="800">@{esc(data['login'])}</text>
    <text x="342" y="146" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11.5">GitHub Handle</text>

    <rect x="497" y="96" width="156" height="66" rx="12" fill="#131c2e" stroke="#253554" stroke-width="1.2"/>
    <text x="514" y="125" fill="#4ade80" font-family="'Segoe UI', sans-serif" font-size="16.5" font-weight="800">{data['repos']} Repos • {data['stars']}★</text>
    <text x="514" y="146" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11.5">Public Proof</text>

    <rect x="669" y="96" width="156" height="66" rx="12" fill="#131c2e" stroke="#253554" stroke-width="1.2"/>
    <text x="686" y="125" fill="#f472b6" font-family="'Segoe UI', sans-serif" font-size="16.5" font-weight="800">{data['contribs']} Contribs</text>
    <text x="686" y="146" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11.5">Last 12 Months</text>

    {''.join(skill_bars)}

    {falling_snow_layer(w, h, seed=505, count=30)}
    {corner_snow_layer(w, h, scale=1.02)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def build_project_card(
    seed: int,
    clip_id: str,
    title: str,
    subtitle: str,
    stack: str,
    accent: str,
    icon_svg: str,
    extra_css: str,
) -> str:
    w, h = 438, 196
    css = snow_shared_css(h) + extra_css
    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    {snow_shared_defs(w, h, clip_id, 16)}
  </defs>
  <style>{css}</style>
  <g clip-path="url(#{clip_id})">
    <rect width="{w}" height="{h}" fill="url(#arcticBg)"/>
    <rect x="30" y="44" width="98" height="98" rx="12" fill="#111a2e" stroke="{accent}" stroke-opacity="0.48" stroke-width="1.2"/>
    {icon_svg}

    <circle cx="152" cy="56" r="4" fill="#4ade80"/>
    <text x="164" y="60" fill="{accent}" font-family="'Fira Code', monospace" font-size="10.2" font-weight="600">FEATURED BUILD • CLICK TO OPEN ↗</text>
    <text x="148" y="86" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="16" font-weight="800">{esc(title)}</text>
    <text x="148" y="108" fill="#cbd5e1" font-family="'Segoe UI', sans-serif" font-size="11.5">{esc(subtitle)}</text>

    <rect x="148" y="124" width="252" height="24" rx="7" fill="#131c2e" stroke="#253554"/>
    <text x="160" y="140" fill="#94a3b8" font-family="'Fira Code', monospace" font-size="10.5">{esc(stack)}</text>

    {falling_snow_layer(w, h, seed=seed, count=20)}
    {corner_snow_layer(w, h, scale=0.78)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def build_all_project_cards() -> dict[str, str]:
    boq_icon = """
      <g stroke="#38bdf8" stroke-opacity="0.45" stroke-width="1">
        <rect x="42" y="56" width="74" height="74" fill="none"/>
        <line x1="42" y1="88" x2="116" y2="88"/><line x1="79" y1="56" x2="79" y2="130"/>
        <rect x="48" y="62" width="24" height="20" fill="#38bdf8" fill-opacity="0.16"/>
      </g>
      <rect class="scan-y" x="40" y="58" width="78" height="3" rx="1.5" fill="#7dd3fc"/>
      <text x="79" y="114" text-anchor="middle" fill="#e0f2fe" font-family="monospace" font-size="9" font-weight="700">CAD→BOQ</text>"""
    boq_css = """
      @keyframes scanY { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(64px); } }
      .scan-y { animation: scanY 3s ease-in-out infinite; }"""

    rag_icon = """
      <line x1="54" y1="74" x2="102" y2="93" stroke="#a78bfa" stroke-width="1.4" opacity="0.6"/>
      <line x1="54" y1="112" x2="102" y2="93" stroke="#38bdf8" stroke-width="1.4" opacity="0.6"/>
      <line x1="54" y1="74" x2="54" y2="112" stroke="#f472b6" stroke-width="1.2" opacity="0.5"/>
      <circle cx="54" cy="74" r="7" fill="#1e1b4b" stroke="#a78bfa" stroke-width="1.8"/>
      <circle cx="54" cy="112" r="7" fill="#172554" stroke="#38bdf8" stroke-width="1.8"/>
      <circle class="node-p" cx="102" cy="93" r="10" fill="#311042" stroke="#f472b6" stroke-width="2"/>
      <text x="102" y="96" text-anchor="middle" fill="#f8fafc" font-family="monospace" font-size="8" font-weight="700">AI</text>"""
    rag_css = """
      @keyframes nodeP { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.18); } }
      .node-p { animation: nodeP 2.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }"""

    rt_icon = """
      <rect x="42" y="60" width="52" height="18" rx="6" fill="#0f766e" stroke="#2dd4bf" stroke-width="1.2"/>
      <rect x="66" y="86" width="52" height="18" rx="6" fill="#1e3a8a" stroke="#38bdf8" stroke-width="1.2"/>
      <rect class="msg-pop" x="42" y="112" width="60" height="18" rx="6" fill="#312e81" stroke="#a78bfa" stroke-width="1.2"/>
      <circle cx="54" cy="121" r="2.2" fill="#e0f2fe"/><circle cx="62" cy="121" r="2.2" fill="#e0f2fe"/><circle cx="70" cy="121" r="2.2" fill="#e0f2fe"/>"""
    rt_css = """
      @keyframes msgPop { 0%, 100% { opacity: 0.55; transform: translateY(2px); } 50% { opacity: 1; transform: translateY(-2px); } }
      .msg-pop { animation: msgPop 2.1s ease-in-out infinite; }"""

    wf_icon = """
      <path id="wfLine" d="M 46,118 L 70,72 L 94,104 L 112,68" stroke="#4ade80" stroke-width="2" fill="none" stroke-linecap="round"/>
      <circle cx="46" cy="118" r="5" fill="#064e3b" stroke="#4ade80" stroke-width="1.5"/>
      <circle cx="70" cy="72" r="5" fill="#064e3b" stroke="#4ade80" stroke-width="1.5"/>
      <circle cx="94" cy="104" r="5" fill="#064e3b" stroke="#4ade80" stroke-width="1.5"/>
      <circle cx="112" cy="68" r="5" fill="#064e3b" stroke="#4ade80" stroke-width="1.5"/>
      <circle r="3.5" fill="#fef08a">
        <animateMotion dur="2.4s" repeatCount="indefinite"><mpath href="#wfLine"/></animateMotion>
      </circle>"""

    return {
        "project-boq.svg": build_project_card(
            601, "pBoqClip", "BOQ-from-CAD Engine", "Automated BOQ extraction from CAD geometry",
            "Python • CAD Parsing • Cost AI", "#38bdf8", boq_icon, boq_css
        ),
        "project-rag.svg": build_project_card(
            602, "pRagClip", "RAG Platform & AI Agent", "Privacy-first semantic retrieval & LLM engine",
            "Python • Vector RAG • Next.js", "#a78bfa", rag_icon, rag_css
        ),
        "project-realtime.svg": build_project_card(
            603, "pRtClip", "Realtime Collab & Chat", "Encrypted live sync & modern messaging UI",
            "Next.js • TypeScript • Tailwind", "#2dd4bf", rt_icon, rt_css
        ),
        "project-workflow.svg": build_project_card(
            604, "pWfClip", "Kotlin Workflow & ERP", "Android automation & smart task reminders",
            "Kotlin • TypeScript • Automation", "#4ade80", wf_icon, ""
        ),
    }


def build_activity_bar(data: dict[str, Any]) -> str:
    w, h = 900, 275
    css = snow_shared_css(h) + """
    @keyframes eqBreath {
      0%, 100% { transform: scaleY(0.86); opacity: 0.88; }
      50%      { transform: scaleY(1.06); opacity: 1; }
    }
    @keyframes scannerSweep {
      0%   { transform: translateX(-80px); }
      100% { transform: translateX(620px); }
    }
    @keyframes packetRun {
      0%   { transform: translateX(0px); opacity: 0; }
      10%  { opacity: 1; }
      90%  { opacity: 1; }
      100% { transform: translateX(675px); opacity: 0; }
    }
    @keyframes pulseGreen {
      0%, 100% { opacity: 1; transform: scale(1); }
      50%      { opacity: 0.45; transform: scale(1.35); }
    }
    .eq-active { animation: eqBreath 2.6s ease-in-out var(--dl, 0s) infinite; }
    .eq-scan   { animation: scannerSweep 4.5s linear infinite; }
    .pkt-run   { animation: packetRun 3.8s linear infinite; }
    .live-dot  { animation: pulseGreen 1.8s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }"""

    last30 = data["last_30_days"][-30:]
    max_cnt = max([c for _, c in last30] + [1])
    bars_svg: list[str] = []
    bar_base_y = 148
    start_x = 46
    step_x = 18.2
    for i, (_d_str, cnt) in enumerate(last30):
        bx = start_x + i * step_x
        if cnt == 0:
            bh = 11
            bars_svg.append(
                f'<rect x="{bx:.1f}" y="{bar_base_y - bh}" width="11" height="{bh}" rx="3.5" fill="#17233b" stroke="#253554" stroke-width="0.8"/>'
            )
        else:
            bh = int(22 + (cnt / max_cnt) * 52)
            grad = "eqHighGrad" if cnt >= 3 else "eqMidGrad"
            dl = -0.18 * i
            bars_svg.append(
                f'<g transform="translate({bx:.1f}, {bar_base_y})">'
                f'<rect class="eq-active" style="--dl:{dl:.2f}s" x="0" y="{-bh}" width="11" height="{bh}" rx="3.5" fill="url(#{grad})"/>'
                f'</g>'
                f'<text x="{bx+5.5:.1f}" y="{bar_base_y - bh - 5}" text-anchor="middle" fill="#bae6fd" font-family="monospace" font-size="8.5" font-weight="700">{cnt}</text>'
            )

    recent_cards: list[str] = []
    for idx, repo in enumerate(data["recent_repos"][:3]):
        rx = 608
        ry = 64 + idx * 34
        dot_col = LANG_COLORS.get(repo["lang"], "#7dd3fc")
        rname = clip_text(repo["name"], 21)
        recent_cards.append(
            f'<rect x="{rx}" y="{ry}" width="252" height="28" rx="7" fill="#111a2e" stroke="#233250"/>'
            f'<circle cx="{rx+13}" cy="{ry+14}" r="3.5" fill="{dot_col}"/>'
            f'<text x="{rx+23}" y="{ry+18}" fill="#f1f5f9" font-family="\'Fira Code\', monospace" font-size="10.2" font-weight="600">{esc(rname)}</text>'
            f'<text x="{rx+242}" y="{ry+18}" text-anchor="end" fill="#7dd3fc" font-family="\'Fira Code\', monospace" font-size="10">{esc(repo["pushed"])}</text>'
        )

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    {snow_shared_defs(w, h, "actClip", 16)}
    <clipPath id="eqZoneClip">
      <rect x="40" y="64" width="554" height="92" rx="10"/>
    </clipPath>
    <linearGradient id="eqMidGrad" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#0284c7"/>
      <stop offset="100%" stop-color="#7dd3fc"/>
    </linearGradient>
    <linearGradient id="eqHighGrad" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="55%" stop-color="#a78bfa"/>
      <stop offset="100%" stop-color="#f472b6"/>
    </linearGradient>
    <linearGradient id="scanGlow" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#bae6fd" stop-opacity="0.2"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>{css}</style>

  <g clip-path="url(#actClip)">
    <rect width="{w}" height="{h}" fill="url(#arcticBg)"/>

    <circle cx="52" cy="40" r="4.5" fill="#4ade80" class="live-dot"/>
    <text x="65" y="44" fill="#f8fafc" font-family="'Fira Code', monospace" font-size="13" font-weight="700">LIVE REPOSITORY ACTIVITY BAR</text>
    <rect x="330" y="29" width="276" height="22" rx="11" fill="#131c2e" stroke="#2dd4bf" stroke-opacity="0.5"/>
    <text x="468" y="44" text-anchor="middle" fill="#5eead4" font-family="'Fira Code', monospace" font-size="10.5">CONNECTED: Ajeesh-iv/Ajeesh-iv • main</text>
    <text x="854" y="44" text-anchor="end" fill="#94a3b8" font-family="'Fira Code', monospace" font-size="10.5">Synced {esc(data['updated_utc'])}</text>

    <!-- Left: 30-Day Animated Commit Equalizer -->
    <rect x="40" y="64" width="554" height="106" rx="10" fill="#0d1526" stroke="#1e293b" stroke-width="1.2"/>
    <line x1="48" y1="100" x2="586" y2="100" stroke="#1e293b" stroke-dasharray="3 4" stroke-width="0.8"/>
    <line x1="48" y1="124" x2="586" y2="124" stroke="#1e293b" stroke-dasharray="3 4" stroke-width="0.8"/>
    <g clip-path="url(#eqZoneClip)">
      {''.join(bars_svg)}
      <rect class="eq-scan" x="40" y="64" width="76" height="92" fill="url(#scanGlow)"/>
    </g>
    <text x="50" y="164" fill="#64748b" font-family="'Fira Code', monospace" font-size="9.5">30 DAYS AGO</text>
    <text x="317" y="164" text-anchor="middle" fill="#7dd3fc" font-family="'Fira Code', monospace" font-size="9.5">LAST 30-DAY CONTRIBUTION PULSE ({data['contribs']} YEARLY)</text>
    <text x="584" y="164" text-anchor="end" fill="#4ade80" font-family="'Fira Code', monospace" font-size="9.5">TODAY</text>

    <!-- Right: Latest Pushed Repos Feed -->
    <text x="608" y="59" fill="#c4b5fd" font-family="'Fira Code', monospace" font-size="10.5" font-weight="700">RECENT REPO PUSHES</text>
    {''.join(recent_cards)}

    <!-- Bottom: Connected Commit & Push Sync Rail -->
    <rect x="40" y="186" width="820" height="58" rx="11" fill="#111a2e" stroke="#253554" stroke-width="1.2"/>
    <text x="58" y="206" fill="#bae6fd" font-family="'Fira Code', monospace" font-size="10.5" font-weight="700">AUTO-SYNC PIPELINE (EASY COMMIT &amp; PUSH)</text>
    <text x="842" y="206" text-anchor="end" fill="#4ade80" font-family="'Fira Code', monospace" font-size="10.5">● WORKFLOW ACTIVE</text>

    <line x1="66" y1="226" x2="742" y2="226" stroke="#1e293b" stroke-width="4" stroke-linecap="round"/>
    <line x1="66" y1="226" x2="742" y2="226" stroke="#38bdf8" stroke-opacity="0.35" stroke-width="2" stroke-dasharray="6 6"/>
    <g class="pkt-run" transform="translate(66, 226)">
      <circle cx="0" cy="0" r="6" fill="#7dd3fc" opacity="0.48"/>
      <circle cx="0" cy="0" r="3.2" fill="#ffffff"/>
    </g>

    <circle cx="66" cy="226" r="5" fill="#38bdf8"/><text x="77" y="230" fill="#e2e8f0" font-family="monospace" font-size="10">Workspace</text>
    <circle cx="230" cy="226" r="5" fill="#a78bfa"/><text x="241" y="230" fill="#e2e8f0" font-family="monospace" font-size="10">git commit</text>
    <circle cx="400" cy="226" r="5" fill="#f472b6"/><text x="411" y="230" fill="#e2e8f0" font-family="monospace" font-size="10">git push</text>
    <circle cx="566" cy="226" r="5" fill="#2dd4bf"/><text x="577" y="230" fill="#e2e8f0" font-family="monospace" font-size="10">GH Actions</text>
    <circle cx="742" cy="226" r="5" fill="#4ade80"/><text x="753" y="230" fill="#4ade80" font-family="monospace" font-size="10" font-weight="700">Live SVG</text>

    {falling_snow_layer(w, h, seed=707, count=28)}
    {corner_snow_layer(w, h, scale=1.0)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def build_stats_hud(data: dict[str, Any]) -> str:
    w, h = 900, 275
    css = snow_shared_css(h) + """
    @keyframes donutTurn {
      from { transform: rotate(-90deg); }
      to   { transform: rotate(270deg); }
    }
    @keyframes ringGlow {
      0%, 100% { stroke-opacity: 0.7; }
      50%      { stroke-opacity: 1; }
    }
    .donut-rot { animation: donutTurn 36s linear infinite; transform-origin: 0px 0px; }
    .ring-gl   { animation: ringGlow 3s ease-in-out infinite; }"""

    r = 44
    circ = 2 * math.pi * r
    offset = 0.0
    donut_segs = []
    lang_rows = []
    for idx, (lname, pct, lcol) in enumerate(data["top_langs"][:5]):
        seg = (pct / 100.0) * circ
        donut_segs.append(
            f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="{lcol}" stroke-width="12" '
            f'stroke-dasharray="{max(2.0, seg - 1.5):.2f} {circ:.2f}" stroke-dashoffset="{-offset:.2f}" stroke-linecap="butt"/>'
        )
        offset += seg
        ry = 98 + idx * 28
        lang_rows.append(
            f'<circle cx="48" cy="{ry}" r="4.5" fill="{lcol}"/>'
            f'<text x="60" y="{ry+4}" fill="#e2e8f0" font-family="\'Segoe UI\', sans-serif" font-size="11.5" font-weight="600">{esc(lname)}</text>'
            f'<text x="176" y="{ry+4}" text-anchor="end" fill="#94a3b8" font-family="\'Fira Code\', monospace" font-size="11">{pct:.1f}%</text>'
        )

    # Crisp vector trophy icons (never relies on OS emoji rendering)
    trophy_icons = [
        # Trophy cup
        '<path d="M -7,-7 H 7 V -2 A 7,7 0 0,1 -7,-2 Z M -10,-6 H -7 V -2 Q -10,-2 -10,-6 Z M 7,-6 H 10 Q 10,-2 7,-2 Z M 0,5 V 9 M -4,9 H 4" stroke="#fbbf24" stroke-width="1.6" fill="none" stroke-linecap="round"/>',
        # Star
        '<polygon points="0,-9 2.6,-3 9,-2.5 4,1.8 5.6,8 0,4.6 -5.6,8 -4,1.8 -9,-2.5 -2.6,-3" fill="#7dd3fc"/>',
        # Snowflake
        '<path d="M 0,-8 L 0,8 M -7,-4 L 7,4 M -7,4 L 7,-4" stroke="#a78bfa" stroke-width="2" stroke-linecap="round"/><circle cx="0" cy="0" r="2.2" fill="#e0f2fe"/>',
        # Lightning bolt
        '<path d="M 1,-9 L -6,1 H 0 L -2,9 L 6,-1 H 0 Z" fill="#4ade80"/>',
    ]

    trophies = [
        (trophy_icons[0], "20+ Repos", f"{data['repos']} Public", "#fbbf24"),
        (trophy_icons[1], "Star Magnet", f"{data['stars']} Stars", "#7dd3fc"),
        (trophy_icons[2], "Winter Code", f"{data['contribs']} Contribs", "#a78bfa"),
        (trophy_icons[3], "Polyglot", "6+ Stacks", "#4ade80"),
    ]
    trophy_svg = []
    for idx, (icon, title, sub, col) in enumerate(trophies):
        tx = 626 + (idx % 2) * 124
        ty = 80 + (idx // 2) * 86
        dl = -0.55 * idx
        trophy_svg.append(
            f'<rect x="{tx}" y="{ty}" width="114" height="74" rx="11" fill="#131c2e" stroke="{col}" stroke-opacity="0.48" stroke-width="1.2"/>'
            f'<g transform="translate({tx+57}, {ty+23})">{icon}</g>'
            f'<text x="{tx+57}" y="{ty+49}" text-anchor="middle" fill="#f8fafc" font-family="\'Segoe UI\', sans-serif" font-size="11.5" font-weight="700">{title}</text>'
            f'<text x="{tx+57}" y="{ty+64}" text-anchor="middle" fill="{col}" font-family="\'Fira Code\', monospace" font-size="10">{sub}</text>'
            f'<circle cx="{tx+100}" cy="{ty+14}" r="2" fill="#ffffff" class="twinkle" style="--dl:{dl:.2f}s"/>'
        )

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    {snow_shared_defs(w, h, "statsClip", 16)}
  </defs>
  <style>{css}</style>
  <g clip-path="url(#statsClip)">
    <rect width="{w}" height="{h}" fill="url(#arcticBg)"/>

    <rect x="34" y="32" width="286" height="214" rx="13" fill="#0d1526" stroke="#1e293b"/>
    <text x="50" y="58" fill="#7dd3fc" font-family="'Fira Code', monospace" font-size="12" font-weight="700">MOST USED LANGUAGES</text>
    {''.join(lang_rows)}
    <g transform="translate(252, 148)">
      <circle cx="0" cy="0" r="{r}" stroke="#1e293b" stroke-width="12" fill="none"/>
      <g class="donut-rot">{''.join(donut_segs)}</g>
      <text x="0" y="4" text-anchor="middle" fill="#f8fafc" font-family="'Fira Code', monospace" font-size="11" font-weight="700">STACK</text>
    </g>

    <rect x="334" y="32" width="268" height="214" rx="13" fill="#0d1526" stroke="#1e293b"/>
    <text x="468" y="58" text-anchor="middle" fill="#c4b5fd" font-family="'Fira Code', monospace" font-size="12" font-weight="700">CONTRIBUTION TELEMETRY</text>

    <circle cx="468" cy="134" r="52" stroke="#1e293b" stroke-width="8" fill="none"/>
    <circle class="ring-gl" cx="468" cy="134" r="52" stroke="#a78bfa" stroke-width="8" stroke-dasharray="255 327" stroke-linecap="round" transform="rotate(-90 468 134)" fill="none"/>
    <text x="468" y="132" text-anchor="middle" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="26" font-weight="800">{data['contribs']}</text>
    <text x="468" y="150" text-anchor="middle" fill="#7dd3fc" font-family="'Fira Code', monospace" font-size="10.5">CONTRIBS / YR</text>

    <text x="388" y="214" text-anchor="middle" fill="#4ade80" font-family="'Segoe UI', sans-serif" font-size="15" font-weight="800">{data['active_days']}</text>
    <text x="388" y="229" text-anchor="middle" fill="#94a3b8" font-family="sans-serif" font-size="10">Active Days</text>
    <text x="468" y="214" text-anchor="middle" fill="#f472b6" font-family="'Segoe UI', sans-serif" font-size="15" font-weight="800">{data['longest_streak']}d</text>
    <text x="468" y="229" text-anchor="middle" fill="#94a3b8" font-family="sans-serif" font-size="10">Best Streak</text>
    <text x="548" y="214" text-anchor="middle" fill="#fbbf24" font-family="'Segoe UI', sans-serif" font-size="15" font-weight="800">{data['followers']}</text>
    <text x="548" y="229" text-anchor="middle" fill="#94a3b8" font-family="sans-serif" font-size="10">Followers</text>

    <rect x="614" y="32" width="252" height="214" rx="13" fill="#0d1526" stroke="#1e293b"/>
    <text x="740" y="58" text-anchor="middle" fill="#5eead4" font-family="'Fira Code', monospace" font-size="12" font-weight="700">WINTER TROPHIES</text>
    {''.join(trophy_svg)}

    {falling_snow_layer(w, h, seed=808, count=28)}
    {corner_snow_layer(w, h, scale=1.0)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def build_snake_banner() -> str:
    w, h = 900, 56
    css = snow_shared_css(h) + """
    @keyframes snakeSlide {
      0%   { transform: translateX(-80px); }
      100% { transform: translateX(920px); }
    }
    .mini-snake { animation: snakeSlide 9s linear infinite; }"""
    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>{snow_shared_defs(w, h, "snkClip", 14)}</defs>
  <style>{css}</style>
  <g clip-path="url(#snkClip)">
    <rect width="{w}" height="{h}" fill="url(#arcticBg)"/>
    <g class="mini-snake" opacity="0.55">
      <rect x="0" y="24" width="10" height="8" rx="2" fill="#2dd4bf"/>
      <rect x="13" y="24" width="10" height="8" rx="2" fill="#38bdf8"/>
      <rect x="26" y="24" width="10" height="8" rx="2" fill="#7dd3fc"/>
      <rect x="39" y="24" width="12" height="8" rx="3" fill="#a78bfa"/>
    </g>
    <circle cx="242" cy="28" r="4.5" fill="#4ade80"/>
    <text x="458" y="33" text-anchor="middle" fill="#bae6fd" font-family="'Fira Code', monospace" font-size="13" font-weight="700">LIVE CONTRIBUTION SNAKE • SNOWY WINTER GRID</text>
    {falling_snow_layer(w, h, seed=909, count=16)}
    {corner_snow_layer(w, h, scale=0.65)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="14" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def build_footer_snow() -> str:
    w, h = 900, 165
    css = snow_shared_css(h) + """
    @keyframes footerGlow {
      0%, 100% { opacity: 0.65; }
      50%      { opacity: 1; }
    }
    .f-glow { animation: footerGlow 4s ease-in-out infinite; }"""
    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    {snow_shared_defs(w, h, "footClip", 16)}
    <linearGradient id="footAurora" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0"/>
      <stop offset="50%" stop-color="#a78bfa" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#2dd4bf" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>{css}</style>
  <g clip-path="url(#footClip)">
    <rect width="{w}" height="{h}" fill="url(#arcticBg)"/>
    <path class="f-glow" d="M 0,105 Q 230,30 460,92 T 900,55 L 900,165 L 0,165 Z" fill="url(#footAurora)"/>
    <path d="M 0,136 Q 210,110 450,134 T 900,124 L 900,165 L 0,165 Z" fill="#132038"/>
    <path d="M 0,148 Q 270,130 560,148 T 900,140 L 900,165 L 0,165 Z" fill="#e0f2fe" opacity="0.18"/>

    <text x="450" y="58" text-anchor="middle" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="19" font-weight="700">"Always learning, always building."</text>
    <text x="450" y="86" text-anchor="middle" fill="#94a3b8" font-family="'Fira Code', monospace" font-size="12">CRAFTED BY AJEESH I V • CONNECTED TO Ajeesh-iv/Ajeesh-iv • WINTER 2026</text>

    {falling_snow_layer(w, h, seed=1010, count=32)}
    {corner_snow_layer(w, h, scale=1.0)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    data = fetch_live_github_data()
    avatar_uri = get_avatar_data_uri()

    outputs: dict[str, str] = {
        "hero-banner.svg": build_hero_banner(data),
        "snow-divider.svg": build_snow_divider(seed=77),
        "card-interfaces.svg": build_card_interfaces(),
        "card-mindset.svg": build_card_mindset(),
        "tech-orbit.svg": build_tech_orbit(),
        "id-card.svg": build_id_card(data, avatar_uri),
        "activity-bar.svg": build_activity_bar(data),
        "stats-hud.svg": build_stats_hud(data),
        "snake-banner.svg": build_snake_banner(),
        "footer-snow.svg": build_footer_snow(),
    }
    outputs.update(build_all_project_cards())

    for fname, content in outputs.items():
        target = ASSETS_DIR / fname
        target.write_text(content, encoding="utf-8")
        print(f"Generated {target.relative_to(ROOT_DIR)} ({len(content.encode('utf-8'))} bytes)")


if __name__ == "__main__":
    main()
