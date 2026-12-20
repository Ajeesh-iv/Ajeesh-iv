#!/usr/bin/env python3
"""Generate fully animated, snowy Christmas & Winter GitHub profile SVGs for Ajeesh-iv."""

from __future__ import annotations

import base64
import datetime as dt
import html
import json
import math
import os
import random
import re
import subprocess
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
        {"name": "Ajeesh-iv", "lang": "SVG / Actions", "pushed": "Today", "desc": "Winter Christmas Profile"},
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
      <stop offset="0%" stop-color="#7dd3fc" stop-opacity="0.65"/>
      <stop offset="50%" stop-color="#fb7185" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#e0f2fe" stop-opacity="0.65"/>
    </linearGradient>
    <linearGradient id="snowCapGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="68%" stop-color="#e0f2fe"/>
      <stop offset="100%" stop-color="#93c5fd" stop-opacity="0.9"/>
    </linearGradient>
    <linearGradient id="snowBankGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="58%" stop-color="#e0f2fe"/>
      <stop offset="100%" stop-color="#7dd3fc" stop-opacity="0.86"/>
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
      10%  {{ opacity: 0.92; }}
      50%  {{ transform: translate(13px, {mid}px); opacity: 0.85; }}
      90%  {{ opacity: 0.88; }}
      100% {{ transform: translate(-8px, {travel}px); opacity: 0; }}
    }}
    @keyframes snowFallB {{
      0%   {{ transform: translate(0px, -18px); opacity: 0; }}
      12%  {{ opacity: 0.82; }}
      50%  {{ transform: translate(-14px, {mid}px); opacity: 0.76; }}
      88%  {{ opacity: 0.8; }}
      100% {{ transform: translate(9px, {travel}px); opacity: 0; }}
    }}
    @keyframes crystalSpin {{
      from {{ transform: rotate(0deg); }}
      to   {{ transform: rotate(360deg); }}
    }}
    @keyframes frostTwinkle {{
      0%, 100% {{ opacity: 0.32; transform: scale(0.75); }}
      50%      {{ opacity: 1; transform: scale(1.18); }}
    }}
    @keyframes bulbGlowA {{
      0%, 100% {{ opacity: 0.48; }}
      50%      {{ opacity: 1; }}
    }}
    @keyframes bulbGlowB {{
      0%, 100% {{ opacity: 1; }}
      50%      {{ opacity: 0.45; }}
    }}
    .sf-a {{ animation: snowFallA var(--d, 8s) linear var(--dl, 0s) infinite; }}
    .sf-b {{ animation: snowFallB var(--d, 10s) linear var(--dl, 0s) infinite; }}
    .sf-spin {{ animation: crystalSpin 7s linear infinite; transform-origin: 0px 0px; }}
    .twinkle {{ animation: frostTwinkle 2.8s ease-in-out var(--dl, 0s) infinite; transform-box: fill-box; transform-origin: center; }}
    .bulb-a {{ animation: bulbGlowA 2.2s ease-in-out var(--dl, 0s) infinite; }}
    .bulb-b {{ animation: bulbGlowB 2.2s ease-in-out var(--dl, 0s) infinite; }}"""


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


def full_snow_frame_layer(
    w: int,
    h: int,
    scale: float = 1.0,
    show_lights: bool = True,
    top_thick: float = 12.0,
    bot_thick: float = 11.0,
) -> str:
    """Render continuous snow across the ENTIRE top & bottom edges, corner snowdrifts, icicles, and Christmas string lights."""
    # Build smooth undulating full-width top snow wave
    steps = max(8, w // 70)
    dx = w / steps
    top_pts = []
    bot_pts = []
    icicles = []
    for i in range(steps + 1):
        x = i * dx
        # Thicker near both corners, gentler wave across middle
        edge_dist = min(x, w - x)
        corner_boost = max(0.0, 1.0 - edge_dist / (95.0 * scale))
        ty = top_thick + corner_boost * (16.0 * scale) + math.sin(i * 1.45) * 3.2
        by = h - (bot_thick + corner_boost * (16.0 * scale) + math.cos(i * 1.35) * 3.0)
        top_pts.append((x, ty))
        bot_pts.append((x, by))
        if 0 < i < steps and i % 2 == 1 and top_thick >= 7:
            ih = 7.0 + (i % 3) * 3.5
            icicles.append(
                f'<path d="M {x-3:.1f},{ty-2:.1f} Q {x:.1f},{ty+ih:.1f} {x+3:.1f},{ty-2:.1f} Z" '
                f'fill="#bae6fd" opacity="0.72"/>'
            )

    def wave_path(pts: list[tuple[float, float]], base_y: float) -> str:
        d = [f"M 0,{base_y:.1f} L {pts[0][0]:.1f},{pts[0][1]:.1f}"]
        for idx in range(len(pts) - 1):
            x0, y0 = pts[idx]
            x1, y1 = pts[idx + 1]
            mx = (x0 + x1) / 2
            my = (y0 + y1) / 2
            d.append(f"Q {x0:.1f},{y0:.1f} {mx:.1f},{my:.1f}")
        d.append(f"L {pts[-1][0]:.1f},{pts[-1][1]:.1f} L {w},{base_y:.1f} Z")
        return " ".join(d)

    top_shadow_pts = [(x, y + 4.5) for x, y in top_pts]
    bot_shadow_pts = [(x, y - 4.5) for x, y in bot_pts]

    lights_svg = ""
    if show_lights:
        wire_pts = []
        bulbs = []
        bulb_colors = ["#fb7185", "#fbbf24", "#4ade80", "#38bdf8"]
        n_bulbs = max(6, w // 48)
        bx_step = (w - 84) / n_bulbs
        for k in range(n_bulbs + 1):
            bx = 42 + k * bx_step
            sag = 4.5 * abs(math.sin(k * 0.9))
            by = top_thick + 5.5 + sag
            wire_pts.append((bx, by))
            if k < n_bulbs:
                col = bulb_colors[k % len(bulb_colors)]
                cls = "bulb-a" if k % 2 == 0 else "bulb-b"
                dl = -0.35 * (k % 5)
                bulbs.append(
                    f'<line x1="{bx:.1f}" y1="{by:.1f}" x2="{bx:.1f}" y2="{by+4:.1f}" stroke="#475569" stroke-width="1"/>'
                    f'<circle class="{cls}" style="--dl:{dl:.2f}s" cx="{bx:.1f}" cy="{by+6:.1f}" r="5.2" fill="{col}" opacity="0.26"/>'
                    f'<circle class="{cls}" style="--dl:{dl:.2f}s" cx="{bx:.1f}" cy="{by+6:.1f}" r="2.7" fill="{col}"/>'
                )
        wire_d = "M " + " L ".join(f"{px:.1f},{py:.1f}" for px, py in wire_pts)
        lights_svg = (
            f'<path d="{wire_d}" stroke="#334155" stroke-width="1.1" fill="none" opacity="0.8"/>'
            + "".join(bulbs)
        )

    return f"""
  <g class="full-snow-frame" pointer-events="none">
    <!-- Full Top Snow Blanket + Icicles -->
    <path d="{wave_path(top_shadow_pts, 0)}" fill="#7dd3fc" opacity="0.28"/>
    <path d="{wave_path(top_pts, 0)}" fill="url(#snowCapGrad)"/>
    {''.join(icicles)}
    {lights_svg}

    <!-- Full Bottom Snowbank -->
    <path d="{wave_path(bot_shadow_pts, h)}" fill="#38bdf8" opacity="0.24"/>
    <path d="{wave_path(bot_pts, h)}" fill="url(#snowBankGrad)"/>
    <path class="twinkle" style="--dl:-0.5s" d="M 28,{h-8} L 28,{h-14} M 25,{h-11} L 31,{h-11}" stroke="#ffffff" stroke-width="1.2" stroke-linecap="round"/>
    <path class="twinkle" style="--dl:-1.4s" d="M {w-28},{h-8} L {w-28},{h-14} M {w-31},{h-11} L {w-25},{h-11}" stroke="#ffffff" stroke-width="1.2" stroke-linecap="round"/>
  </g>"""


def draw_santa_claus(cx: int, cy: int) -> str:
    """Crisp animated Christmas Grandpa (Santa Claus) with gift sack & waving hand."""
    return f"""
  <g transform="translate({cx}, {cy})">
    <g class="santa-bob">
      <!-- Toy Sack Behind Shoulder -->
      <ellipse cx="-24" cy="14" rx="18" ry="24" fill="#991b1b" stroke="#fca5a5" stroke-opacity="0.4" stroke-width="1.2" transform="rotate(-14 -24 14)"/>
      <path d="M -30,-6 L -22,-14 L -16,-6 Z" fill="#b91c1c"/>
      <rect x="-28" y="-8" width="12" height="3" rx="1.5" fill="#fbbf24"/>

      <!-- Boots -->
      <ellipse cx="-11" cy="52" rx="10" ry="6" fill="#0f172a"/>
      <ellipse cx="11" cy="52" rx="10" ry="6" fill="#0f172a"/>

      <!-- Red Velvet Coat & Fluffy Fur Hem -->
      <path d="M -26,46 Q -28,10 -15,0 L 15,0 Q 28,10 26,46 Z" fill="#dc2626" stroke="#fecaca" stroke-opacity="0.35" stroke-width="1"/>
      <rect x="-28" y="41" width="56" height="9" rx="4.5" fill="#f8fafc"/>
      <!-- Black Belt + Gold Buckle -->
      <rect x="-25" y="23" width="50" height="7" rx="2" fill="#0f172a"/>
      <rect x="-7" y="21.5" width="14" height="10" rx="2" fill="none" stroke="#fbbf24" stroke-width="2.4"/>

      <!-- Left Arm Resting -->
      <path d="M -21,8 Q -31,20 -24,28" stroke="#dc2626" stroke-width="9" stroke-linecap="round" fill="none"/>
      <circle cx="-24" cy="29" r="5" fill="#f8fafc"/>

      <!-- Right Waving Arm -->
      <g class="santa-wave" transform="translate(18, 8)">
        <path d="M 0,0 Q 15,-8 21,-22" stroke="#dc2626" stroke-width="9" stroke-linecap="round" fill="none"/>
        <circle cx="21" cy="-22" r="5.5" fill="#f8fafc"/>
        <circle cx="22" cy="-24" r="4.5" fill="#16a34a"/>
      </g>

      <!-- Head & Rosy Face -->
      <circle cx="0" cy="-14" r="16" fill="#fed7aa"/>
      <circle cx="-7" cy="-12" r="3" fill="#fb7185" opacity="0.55"/>
      <circle cx="7" cy="-12" r="3" fill="#fb7185" opacity="0.55"/>
      <!-- Glasses & Eyes -->
      <circle cx="-5.5" cy="-16" r="4.2" fill="none" stroke="#fbbf24" stroke-width="1.3"/>
      <circle cx="5.5" cy="-16" r="4.2" fill="none" stroke="#fbbf24" stroke-width="1.3"/>
      <line x1="-1.3" y1="-16" x2="1.3" y2="-16" stroke="#fbbf24" stroke-width="1.2"/>
      <circle cx="-5.5" cy="-16" r="1.6" fill="#0f172a"/>
      <circle cx="5.5" cy="-16" r="1.6" fill="#0f172a"/>
      <circle cx="0" cy="-12" r="2.2" fill="#f43f5e"/>

      <!-- Fluffy White Beard & Mustache -->
      <path d="M -16,-11 C -19,6 -9,18 0,18 C 9,18 19,6 16,-11 C 11,-5 5,-3 0,-4 C -5,-3 -11,-5 -16,-11 Z" fill="#ffffff"/>
      <path d="M -12,-9 Q -5,-5 0,-9 Q 5,-5 12,-9" fill="#f1f5f9" stroke="#cbd5e1" stroke-width="0.6"/>

      <!-- Santa Hat -->
      <path d="M -16,-22 Q -2,-44 17,-26 L 23,-14 Q 15,-12 13,-18 Q 2,-24 -16,-22 Z" fill="#dc2626"/>
      <rect x="-18" y="-26" width="35" height="7.5" rx="3.75" fill="#ffffff"/>
      <circle cx="24" cy="-13" r="5" fill="#ffffff"/>
    </g>
  </g>"""


def draw_christmas_tree(cx: int, cy: int, scale: float = 1.0) -> str:
    return f"""
  <g transform="translate({cx}, {cy}) scale({scale:.2f})">
    <rect x="-6" y="34" width="12" height="14" rx="2" fill="#78350f"/>
    <polygon points="0,-42 -22,-10 22,-10" fill="#15803d"/>
    <polygon points="0,-24 -28,12 28,12" fill="#166534"/>
    <polygon points="0,-6 -34,36 34,36" fill="#14532d"/>
    <!-- Snow on branches -->
    <path d="M -14,-16 Q 0,-12 14,-16 L 10,-22 Q 0,-18 -10,-22 Z" fill="#e0f2fe" opacity="0.88"/>
    <path d="M -21,4 Q 0,9 21,4 L 16,-2 Q 0,3 -16,-2 Z" fill="#e0f2fe" opacity="0.88"/>
    <!-- Star Topper -->
    <polygon class="twinkle" points="0,-54 3,-46 11,-46 5,-41 7,-33 0,-38 -7,-33 -5,-41 -11,-46 -3,-46" fill="#fbbf24"/>
    <!-- Ornaments -->
    <circle class="bulb-a" cx="-8" cy="-16" r="3" fill="#fb7185"/>
    <circle class="bulb-b" cx="9" cy="-12" r="3" fill="#7dd3fc"/>
    <circle class="bulb-a" cx="-13" cy="6" r="3.2" fill="#fbbf24"/>
    <circle class="bulb-b" cx="6" cy="9" r="3.2" fill="#f472b6"/>
    <circle class="bulb-a" cx="-18" cy="26" r="3.4" fill="#38bdf8"/>
    <circle class="bulb-b" cx="15" cy="24" r="3.4" fill="#fb7185"/>
    <circle class="bulb-a" cx="0" cy="20" r="3.2" fill="#fbbf24"/>
  </g>"""


def draw_gift_box(x: int, y: int, w: int = 24, h: int = 20, box_col: str = "#e11d48", rib_col: str = "#fbbf24") -> str:
    cx = x + w / 2
    return (
        f'<g>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{box_col}"/>'
        f'<rect x="{x-1.5}" y="{y-3}" width="{w+3}" height="6" rx="2" fill="{box_col}" stroke="#ffffff" stroke-opacity="0.25" stroke-width="0.8"/>'
        f'<rect x="{cx-2.2:.1f}" y="{y-3}" width="4.4" height="{h+3}" fill="{rib_col}"/>'
        f'<rect x="{x}" y="{y+h*0.42:.1f}" width="{w}" height="3.5" fill="{rib_col}"/>'
        f'<circle cx="{cx-3:.1f}" cy="{y-5}" r="3" fill="none" stroke="{rib_col}" stroke-width="1.8"/>'
        f'<circle cx="{cx+3:.1f}" cy="{y-5}" r="3" fill="none" stroke="{rib_col}" stroke-width="1.8"/>'
        f'</g>'
    )


def draw_candy_cane(x: int, y: int, scale: float = 1.0) -> str:
    return (
        f'<g transform="translate({x},{y}) scale({scale:.2f})">'
        f'<path d="M 0,26 L 0,8 A 8,8 0 0,1 16,8" stroke="#ffffff" stroke-width="5.5" stroke-linecap="round" fill="none"/>'
        f'<path d="M 0,26 L 0,8 A 8,8 0 0,1 16,8" stroke="#ef4444" stroke-width="5.5" stroke-dasharray="4 4" stroke-linecap="butt" fill="none"/>'
        f'</g>'
    )


def draw_holly(x: int, y: int, scale: float = 1.0) -> str:
    return (
        f'<g transform="translate({x},{y}) scale({scale:.2f})">'
        f'<path d="M 0,0 Q -12,-8 -16,2 Q -8,8 0,0 Z" fill="#16a34a"/>'
        f'<path d="M 0,0 Q 12,-8 16,2 Q 8,8 0,0 Z" fill="#15803d"/>'
        f'<circle cx="-3" cy="1" r="3" fill="#ef4444"/>'
        f'<circle cx="3" cy="1" r="3" fill="#dc2626"/>'
        f'<circle cx="0" cy="-3" r="3" fill="#f43f5e"/>'
        f'</g>'
    )


def draw_santa_hat(cx: int, cy: int, scale: float = 1.0) -> str:
    return (
        f'<g transform="translate({cx},{cy}) scale({scale:.2f}) rotate(12)">'
        f'<path d="M -22,4 Q -4,-30 22,-6 L 26,6 Q 16,6 15,-2 Q 2,-6 -22,4 Z" fill="#dc2626"/>'
        f'<rect x="-24" y="0" width="44" height="8" rx="4" fill="#ffffff"/>'
        f'<circle cx="27" cy="7" r="5.5" fill="#ffffff"/>'
        f'</g>'
    )


def draw_christmas_bells(x: int, y: int, scale: float = 1.0) -> str:
    return (
        f'<g transform="translate({x},{y}) scale({scale:.2f})">'
        f'<path d="M -10,6 C -10,-6 -2,-10 -2,-10 C -2,-10 5,-5 3,7 L -12,9 Z" fill="#fbbf24" transform="rotate(-14)"/>'
        f'<path d="M -3,7 C -5,-5 2,-10 2,-10 C 2,-10 10,-6 10,6 L 12,9 Z" fill="#f59e0b" transform="rotate(14)"/>'
        f'<circle cx="-5" cy="9" r="2.2" fill="#fde047"/>'
        f'<circle cx="5" cy="9" r="2.2" fill="#fde047"/>'
        f'<path d="M -6,-10 Q 0,-15 6,-10 Q 0,-6 -6,-10 Z" fill="#ef4444"/>'
        f'<circle cx="0" cy="-10" r="2.8" fill="#dc2626"/>'
        f'</g>'
    )


def draw_nativity_scene(cx: int, cy: int) -> str:
    """Reverent Jesus Nativity scene: Star of Bethlehem, golden light rays, cross crest, snow-capped stable & Baby Jesus in manger."""
    return f"""
  <g transform="translate({cx}, {cy})">
    <!-- Radiant Star of Bethlehem -->
    <g transform="translate(0, -88)">
      <circle class="twinkle" cx="0" cy="0" r="22" fill="#fde047" opacity="0.16"/>
      <polygon points="0,-24 4.5,-6 22,-3 6,2 14,18 0,7 -14,18 -6,2 -22,-3 -4.5,-6" fill="#fde047" opacity="0.32"/>
      <path class="twinkle" d="M 0,-18 L 3,-3 L 15,0 L 3,3 L 0,20 L -3,3 L -15,0 L -3,-3 Z" fill="#fef08a"/>
      <circle cx="0" cy="0" r="3.2" fill="#ffffff"/>
    </g>
    <!-- Soft Golden Beam Shining Down on Manger -->
    <polygon points="0,-70 -38,32 38,32" fill="#fde047" opacity="0.08"/>

    <!-- Wooden Stable Frame + Snow-Dusted Roof -->
    <rect x="-42" y="-12" width="6" height="50" rx="1.5" fill="#78350f"/>
    <rect x="36" y="-12" width="6" height="50" rx="1.5" fill="#78350f"/>
    <polygon points="-48,-10 0,-42 48,-10" fill="#451a03" stroke="#92400e" stroke-width="1.4"/>
    <!-- Snow on Stable Roof -->
    <path d="M -50,-10 L 0,-44 L 50,-10 L 42,-8 L 0,-36 L -42,-8 Z" fill="url(#snowCapGrad)"/>
    <!-- Golden Cross Crest -->
    <rect x="-2" y="-58" width="4" height="16" rx="1.2" fill="#fde047"/>
    <rect x="-7" y="-53" width="14" height="3.8" rx="1.2" fill="#fde047"/>

    <!-- Wooden Manger Crib with Golden Hay & Baby Jesus -->
    <g transform="translate(0, 20)">
      <!-- X-frame legs -->
      <line x1="-18" y1="0" x2="14" y2="20" stroke="#92400e" stroke-width="4" stroke-linecap="round"/>
      <line x1="18" y1="0" x2="-14" y2="20" stroke="#92400e" stroke-width="4" stroke-linecap="round"/>
      <!-- Hay & Crib Basin -->
      <ellipse cx="0" cy="-1" rx="22" ry="7" fill="#f59e0b"/>
      <path d="M -22,0 L 22,0 L 15,12 L -15,12 Z" fill="#78350f" stroke="#b45309" stroke-width="1"/>
      <!-- Baby Jesus Swaddled + Halo -->
      <circle cx="-8" cy="-8" r="8.5" fill="none" stroke="#fde047" stroke-width="1.6" opacity="0.85"/>
      <ellipse cx="4" cy="-5" rx="11" ry="5.5" fill="#f8fafc" stroke="#e2e8f0" stroke-width="0.8"/>
      <circle cx="-8" cy="-8" r="5" fill="#fed7aa"/>
      <circle cx="-8" cy="-8" r="2.8" fill="#fef3c7" opacity="0.35"/>
    </g>
  </g>"""


def build_hero_banner(data: dict[str, Any]) -> str:
    w, h = 900, 265
    css = snow_shared_css(h) + """
    @keyframes auroraShift {
      0%, 100% { transform: translateX(0px) scaleY(1); opacity: 0.72; }
      50%      { transform: translateX(-28px) scaleY(1.08); opacity: 0.96; }
    }
    @keyframes santaBob {
      0%, 100% { transform: translateY(0px); }
      50%      { transform: translateY(-5px); }
    }
    @keyframes santaWave {
      0%, 100% { transform: rotate(0deg); }
      35%      { transform: rotate(14deg); }
      70%      { transform: rotate(-6deg); }
    }
    @keyframes waveCrystal {
      0%, 100% { transform: rotate(0deg) scale(1); }
      50%      { transform: rotate(180deg) scale(1.08); }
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
    .santa-bob { animation: santaBob 3.4s ease-in-out infinite; }
    .santa-wave { animation: santaWave 1.8s ease-in-out infinite; transform-origin: 0px 0px; }
    .wave-emblem { animation: waveCrystal 10s linear infinite; transform-origin: 0px 0px; }
    .caret { animation: caretBlink 1.1s steps(1) infinite; }
    .anim-float { animation: badgeFloat 4s ease-in-out infinite; }"""

    stars = []
    rng = random.Random(2026)
    for _ in range(30):
        sx = rng.randint(25, w - 25)
        sy = rng.randint(32, h - 60)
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
      <stop offset="30%" stop-color="#38bdf8" stop-opacity="0.32"/>
      <stop offset="65%" stop-color="#a78bfa" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#fb7185" stop-opacity="0.18"/>
    </linearGradient>
    <linearGradient id="auroraB" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#2dd4bf" stop-opacity="0"/>
      <stop offset="45%" stop-color="#4ade80" stop-opacity="0.2"/>
      <stop offset="80%" stop-color="#7dd3fc" stop-opacity="0.3"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="heroTitleGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="55%" stop-color="#bae6fd"/>
      <stop offset="100%" stop-color="#fecdd3"/>
    </linearGradient>
  </defs>
  <style>{css}</style>

  <g clip-path="url(#heroClip)">
    <rect width="{w}" height="{h}" fill="url(#arcticBg)"/>
    <path class="aurora-1" d="M -40,78 Q 180,25 390,82 T 780,55 T 960,75 L 960,0 L -40,0 Z" fill="url(#auroraA)"/>
    <path class="aurora-2" d="M -20,102 Q 240,48 480,98 T 940,68 L 940,0 L -20,0 Z" fill="url(#auroraB)"/>
    {''.join(stars)}

    <path d="M 0,224 Q 190,198 410,222 T 900,210 L 900,265 L 0,265 Z" fill="#111c33" opacity="0.85"/>
    <path d="M 0,238 Q 270,218 540,240 T 900,230 L 900,265 L 0,265 Z" fill="#162440" opacity="0.92"/>

    <!-- Left Corner: Jesus Nativity Theme (Star of Bethlehem + Manger + Cross) -->
    {draw_nativity_scene(108, 186)}

    <!-- Right Corner: Christmas Grandpa (Santa Claus) + Gifts -->
    <g transform="translate(796, 178) scale(-1, 1)">
      {draw_santa_claus(0, 0)}
    </g>
    {draw_gift_box(736, 216, 21, 17, "#0284c7", "#fde047")}
    {draw_gift_box(828, 219, 20, 16, "#16a34a", "#fb7185")}

    <!-- Center: Festive Holiday Pill -->
    <g class="anim-float">
      <rect x="292" y="46" width="316" height="28" rx="14" fill="#132038" stroke="#fb7185" stroke-opacity="0.65" stroke-width="1"/>
      <circle cx="312" cy="60" r="4" fill="#4ade80"/>
      <text x="456" y="64" text-anchor="middle" fill="#ffe4e6" font-family="'Fira Code', monospace" font-size="11" font-weight="600">MERRY CHRISTMAS • WINTER 2026 PROFILE</text>
    </g>

    <!-- Main Greeting -->
    <text x="436" y="128" text-anchor="middle" fill="url(#heroTitleGrad)" font-family="'Segoe UI', -apple-system, sans-serif" font-size="40" font-weight="800" letter-spacing="-0.5">Hi there, I'm Ajeesh</text>
    <g transform="translate(652, 113)">
      <g class="wave-emblem">
        <circle cx="0" cy="0" r="15" fill="#172554" stroke="#7dd3fc" stroke-width="1.5"/>
        <path d="M 0,-9.5 L 0,9.5 M -8.2,-4.7 L 8.2,4.7 M -8.2,4.7 L 8.2,-4.7" stroke="#e0f2fe" stroke-width="1.8" stroke-linecap="round"/>
        <circle cx="0" cy="0" r="2.6" fill="#fb7185"/>
      </g>
    </g>

    <!-- Subtitle + Blinking Caret -->
    <text x="444" y="164" text-anchor="middle" fill="#cbd5e1" font-family="'Segoe UI', -apple-system, sans-serif" font-size="14.8" font-weight="500">Building modern apps, AI agents &amp; interactive web code</text>
    <rect x="652" y="150" width="8" height="15" rx="2" fill="#7dd3fc" class="caret"/>

    <!-- Telemetry Strip -->
    <rect x="210" y="186" width="480" height="33" rx="10" fill="#0f172a" fill-opacity="0.92" stroke="#334155" stroke-width="1"/>
    <text x="288" y="207" text-anchor="middle" fill="#7dd3fc" font-family="'Fira Code', monospace" font-size="11.5">{data['repos']} Public Repos</text>
    <circle cx="364" cy="203" r="2" fill="#fb7185"/>
    <text x="446" y="207" text-anchor="middle" fill="#fde047" font-family="'Fira Code', monospace" font-size="11.5">{data['contribs']} Contributions</text>
    <circle cx="528" cy="203" r="2" fill="#4ade80"/>
    <text x="610" y="207" text-anchor="middle" fill="#4ade80" font-family="'Fira Code', monospace" font-size="11.5">Nagercoil • Open to Build</text>

    {falling_snow_layer(w, h, seed=101, count=36)}
    {full_snow_frame_layer(w, h, scale=1.08, show_lights=True, top_thick=14, bot_thick=14)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="18" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def build_snow_divider(seed: int = 77) -> str:
    w, h = 900, 44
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
      <stop offset="0%" stop-color="#fb7185" stop-opacity="0.3"/>
      <stop offset="50%" stop-color="#7dd3fc" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="#4ade80" stop-opacity="0.3"/>
    </linearGradient>
    <linearGradient id="divBeam" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#fde047" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>{css}</style>
  <g clip-path="url(#divClip)">
    <rect width="{w}" height="{h}" fill="#080d18" rx="12"/>
    <rect x="60" y="21" width="780" height="2" rx="1" fill="url(#divLine)"/>
    <rect class="beam" x="0" y="20" width="180" height="4" rx="2" fill="url(#divBeam)"/>
    <circle cx="190" cy="22" r="3.5" fill="#fb7185" class="bulb-a"/>
    <circle cx="320" cy="22" r="3.5" fill="#fbbf24" class="bulb-b"/>
    {draw_holly(450, 22, scale=0.95)}
    <circle cx="580" cy="22" r="3.5" fill="#4ade80" class="bulb-a"/>
    <circle cx="710" cy="22" r="3.5" fill="#38bdf8" class="bulb-b"/>
    {falling_snow_layer(w, h, seed=seed, count=14)}
    {full_snow_frame_layer(w, h, scale=0.52, show_lights=False, top_thick=8, bot_thick=8)}
  </g>
</svg>"""


def build_card_interfaces() -> str:
    w, h = 438, 255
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
      <stop offset="100%" stop-color="#fb7185"/>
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
    <text x="219" y="46" text-anchor="middle" fill="#7dd3fc" font-family="'Segoe UI', sans-serif" font-size="16" font-weight="700">Interfaces people remember</text>

    <rect x="44" y="60" width="350" height="124" rx="12" fill="#111a2e" stroke="#253554" stroke-width="1.2"/>
    <circle cx="62" cy="74" r="4" fill="#fb7185"/>
    <circle cx="75" cy="74" r="4" fill="#fbbf24"/>
    <circle cx="88" cy="74" r="4" fill="#4ade80"/>
    <rect x="110" y="69" width="160" height="10" rx="5" fill="#1e293b"/>
    <rect x="330" y="68" width="50" height="12" rx="6" fill="#0ea5e9" fill-opacity="0.25" stroke="#38bdf8" stroke-opacity="0.5"/>
    <text x="355" y="77" text-anchor="middle" fill="#7dd3fc" font-family="monospace" font-size="8">LIVE UI</text>

    <rect x="58" y="90" width="150" height="82" rx="8" fill="#090f1d" stroke="#1e293b"/>
    <rect x="70" y="102" width="70" height="6" rx="3" fill="#38bdf8" opacity="0.85"/>
    <rect x="70" y="115" width="112" height="6" rx="3" fill="#a78bfa" opacity="0.65"/>
    <rect x="82" y="128" width="90" height="6" rx="3" fill="#4ade80" opacity="0.7"/>
    <rect x="82" y="141" width="64" height="6" rx="3" fill="#fb7185" opacity="0.75"/>
    <rect x="70" y="154" width="102" height="6" rx="3" fill="#64748b" opacity="0.55"/>

    <rect x="220" y="90" width="160" height="82" rx="8" fill="#090f1d" stroke="#1e293b"/>
    <g transform="translate(238, 160)"><rect class="bar-a" x="0" y="-42" width="14" height="42" rx="4" fill="url(#uiBarGrad)"/></g>
    <g transform="translate(260, 160)"><rect class="bar-b" x="0" y="-54" width="14" height="54" rx="4" fill="url(#uiBarGrad)"/></g>
    <g transform="translate(282, 160)"><rect class="bar-a" style="animation-delay:-0.8s" x="0" y="-36" width="14" height="36" rx="4" fill="url(#uiBarGrad)"/></g>
    <g transform="translate(304, 160)"><rect class="bar-b" style="animation-delay:-1.2s" x="0" y="-50" width="14" height="50" rx="4" fill="url(#uiBarGrad)"/></g>
    <g transform="translate(326, 160)"><rect class="bar-a" style="animation-delay:-1.6s" x="0" y="-44" width="14" height="44" rx="4" fill="url(#uiBarGrad)"/></g>
    <g transform="translate(348, 160)"><rect class="bar-b" style="animation-delay:-0.5s" x="0" y="-30" width="14" height="30" rx="4" fill="url(#uiBarGrad)"/></g>

    <rect class="ui-scan" x="0" y="60" width="90" height="124" fill="url(#sheenUi)"/>
    <g class="cursor-ptr" transform="translate(270, 136)">
      <path d="M0,0 L0,16 L4,12 L8,19 L11,17 L7,10 L13,10 Z" fill="#ffffff" stroke="#0f172a" stroke-width="1"/>
    </g>

    <text x="219" y="206" text-anchor="middle" fill="#cbd5e1" font-family="'Segoe UI', sans-serif" font-size="11.5">Crafting responsive, pixel-accurate web applications</text>
    <text x="219" y="222" text-anchor="middle" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11.5">and fluid 60fps micro-interactions. ↗ Visit portfolio</text>

    <!-- Christmas Theme Elements -->
    {draw_gift_box(382, 213, 21, 17, "#e11d48", "#fbbf24")}
    {draw_candy_cane(32, 206, 0.85)}
    {draw_christmas_bells(368, 42, 0.72)}

    {falling_snow_layer(w, h, seed=202, count=22)}
    {full_snow_frame_layer(w, h, scale=0.88, show_lights=True, top_thick=12, bot_thick=12)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def build_card_mindset() -> str:
    w, h = 438, 255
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
    <text x="219" y="46" text-anchor="middle" fill="#c4b5fd" font-family="'Segoe UI', sans-serif" font-size="16" font-weight="700">Healthy body, curious mind</text>

    <rect x="44" y="60" width="350" height="124" rx="12" fill="#111a2e" stroke="#253554" stroke-width="1.2"/>
    <circle cx="219" cy="122" r="64" fill="url(#mindGlow)"/>

    <path id="sigPath1" d="M 88,100 Q 154,76 219,122 T 350,100" stroke="#38bdf8" stroke-opacity="0.4" stroke-width="1.6" fill="none"/>
    <path id="sigPath2" d="M 88,144 Q 154,168 219,122 T 350,144" stroke="#fb7185" stroke-opacity="0.4" stroke-width="1.6" fill="none"/>
    <circle cx="219" cy="122" r="38" stroke="#fbbf24" stroke-opacity="0.38" stroke-dasharray="6 6" stroke-width="1.4" class="ring-dash"/>

    <circle r="4" fill="#7dd3fc">
      <animateMotion dur="3.1s" repeatCount="indefinite"><mpath href="#sigPath1"/></animateMotion>
    </circle>
    <circle r="4" fill="#fb7185">
      <animateMotion dur="3.7s" begin="-1.4s" repeatCount="indefinite"><mpath href="#sigPath2"/></animateMotion>
    </circle>

    <g>
      <circle cx="88" cy="100" r="14" fill="#0f172a" stroke="#38bdf8" stroke-width="1.5"/>
      <text x="88" y="104" text-anchor="middle" fill="#bae6fd" font-family="monospace" font-size="9.5">AI</text>
      <circle cx="88" cy="144" r="14" fill="#0f172a" stroke="#a78bfa" stroke-width="1.5"/>
      <text x="88" y="148" text-anchor="middle" fill="#ddd6fe" font-family="monospace" font-size="9.5">UI</text>
      <circle cx="350" cy="100" r="14" fill="#0f172a" stroke="#4ade80" stroke-width="1.5"/>
      <text x="350" y="104" text-anchor="middle" fill="#bbf7d0" font-family="monospace" font-size="9.5">API</text>
      <circle cx="350" cy="144" r="14" fill="#0f172a" stroke="#fb7185" stroke-width="1.5"/>
      <text x="350" y="148" text-anchor="middle" fill="#fecdd3" font-family="monospace" font-size="9.5">OPS</text>
    </g>

    <g class="core-orb">
      <circle cx="219" cy="122" r="22" fill="#172554" stroke="#fbbf24" stroke-width="2"/>
      <text x="219" y="126" text-anchor="middle" fill="#fef08a" font-family="monospace" font-size="11" font-weight="700">SYS</text>
    </g>

    <text x="219" y="206" text-anchor="middle" fill="#cbd5e1" font-family="'Segoe UI', sans-serif" font-size="11.5">Continuous exploration, scalable system designs,</text>
    <text x="219" y="222" text-anchor="middle" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11.5">disciplined learning &amp; clean problem solving. ↗ View Repos</text>

    <!-- Christmas Theme Elements -->
    {draw_holly(42, 228, 0.95)}
    {draw_christmas_tree(396, 206, scale=0.52)}
    {draw_christmas_bells(74, 42, 0.72)}

    {falling_snow_layer(w, h, seed=303, count=22)}
    {full_snow_frame_layer(w, h, scale=0.88, show_lights=True, top_thick=12, bot_thick=12)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def build_tech_orbit() -> str:
    w, h = 900, 290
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

    icon_bolt = '<path d="M 6,0 L 1,8 L 5,8 L 4,14 L 10,6 L 6,6 Z" fill="#7dd3fc"/>'
    icon_chip = '<rect x="1" y="2" width="10" height="10" rx="2" stroke="#c4b5fd" stroke-width="1.4" fill="none"/><circle cx="6" cy="7" r="2" fill="#c4b5fd"/>'
    icon_cloud = '<path d="M 3,11 H 10 A 2.5,2.5 0 0,0 10,6 A 3.5,3.5 0 0,0 3.3,5.5 A 2.5,2.5 0 0,0 3,11 Z" fill="#5eead4"/>'

    groups = [
        (icon_bolt, "CORE FRONTEND & UI", 58, "#7dd3fc", [
            ("React.js", "#38bdf8"), ("Next.js", "#7dd3fc"), ("TypeScript", "#60a5fa"), ("Three.js", "#a78bfa"),
        ]),
        (icon_chip, "AI, MOBILE & LANGUAGES", 132, "#c4b5fd", [
            ("Kotlin", "#a78bfa"), ("Python", "#4ade80"), ("AI Prompts", "#f472b6"), ("HTML / CSS", "#fb7185"),
        ]),
        (icon_cloud, "BACKEND, CLOUD & WORKFLOW", 206, "#5eead4", [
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
      <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.28"/>
      <stop offset="55%" stop-color="#a78bfa" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#090f1d" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ringGradA" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fb7185"/>
      <stop offset="50%" stop-color="#fbbf24"/>
      <stop offset="100%" stop-color="#4ade80"/>
    </linearGradient>
    <linearGradient id="ringGradB" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7dd3fc"/>
      <stop offset="50%" stop-color="#a78bfa"/>
      <stop offset="100%" stop-color="#fb7185"/>
    </linearGradient>
  </defs>
  <style>{css}</style>

  <g clip-path="url(#orbitClip)">
    <rect width="{w}" height="{h}" fill="url(#arcticBg)"/>

    <g transform="translate(192, 148)">
      <circle cx="0" cy="0" r="108" fill="url(#orbitGlow)"/>
      <g class="orbit-cw">
        <circle cx="0" cy="0" r="92" stroke="#7dd3fc" stroke-opacity="0.28" stroke-width="1.2" stroke-dasharray="4 7"/>
      </g>

      <g transform="rotate(-24)">
        <path id="orbTrack1" d="M -98,0 A 98,33 0 1,0 98,0 A 98,33 0 1,0 -98,0 Z" stroke="url(#ringGradA)" stroke-width="2" fill="none" opacity="0.92"/>
        <circle r="5" fill="#fb7185">
          <animateMotion dur="5.5s" repeatCount="indefinite"><mpath href="#orbTrack1"/></animateMotion>
        </circle>
        <circle r="4.5" fill="#fbbf24">
          <animateMotion dur="5.5s" begin="-2.75s" repeatCount="indefinite"><mpath href="#orbTrack1"/></animateMotion>
        </circle>
      </g>

      <g transform="rotate(32)">
        <path id="orbTrack2" d="M -98,0 A 98,33 0 1,0 98,0 A 98,33 0 1,0 -98,0 Z" stroke="url(#ringGradB)" stroke-width="1.8" fill="none" opacity="0.85"/>
        <circle r="4.8" fill="#4ade80">
          <animateMotion dur="7s" repeatCount="indefinite"><mpath href="#orbTrack2"/></animateMotion>
        </circle>
        <circle r="4.2" fill="#7dd3fc">
          <animateMotion dur="7s" begin="-3.5s" repeatCount="indefinite"><mpath href="#orbTrack2"/></animateMotion>
        </circle>
      </g>

      <g transform="rotate(86)">
        <ellipse cx="0" cy="0" rx="82" ry="24" stroke="#7dd3fc" stroke-opacity="0.35" stroke-width="1.2" stroke-dasharray="3 5"/>
      </g>

      <g class="core-p">
        <circle cx="0" cy="0" r="30" fill="#0f172a" stroke="#fbbf24" stroke-width="2.2"/>
        <circle cx="0" cy="0" r="24" fill="#172554" stroke="#fb7185" stroke-opacity="0.65" stroke-width="1.2"/>
        <text x="0" y="6" text-anchor="middle" fill="#e0f2fe" font-family="'Fira Code', monospace" font-size="16" font-weight="700">&lt;/&gt;</text>
      </g>
    </g>

    <line x1="362" y1="46" x2="362" y2="246" stroke="#1e293b" stroke-width="1.5"/>

    {''.join(pills_svg)}

    <!-- Christmas Elements -->
    {draw_christmas_tree(848, 226, scale=0.65)}
    {draw_holly(320, 258, 0.95)}
    {draw_gift_box(42, 236, 22, 18, "#dc2626", "#fbbf24")}
    {draw_christmas_bells(74, 52, 0.82)}

    {falling_snow_layer(w, h, seed=404, count=28)}
    {full_snow_frame_layer(w, h, scale=1.02, show_lights=True, top_thick=13, bot_thick=13)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def build_id_card(data: dict[str, Any], avatar_uri: str) -> str:
    w, h = 900, 330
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
    .badge-swing { animation: badgeSwing 5s ease-in-out infinite; transform-origin: 155px 22px; }
    .sheen { animation: sheenSweep 4.8s ease-in-out infinite; }
    .dot-live { animation: dotPulse 1.8s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
    .bar-shimmer { animation: barShimmer 3.2s linear infinite; }"""

    avatar_markup = (
        f'<image href="{avatar_uri}" xlink:href="{avatar_uri}" x="103" y="74" width="104" height="104" preserveAspectRatio="xMidYMid slice"/>'
        if avatar_uri
        else '<circle cx="155" cy="126" r="52" fill="#1e293b"/>'
             '<text x="155" y="134" text-anchor="middle" fill="#7dd3fc" font-size="26" font-weight="700">A</text>'
    )

    skills = [
        ("Frontend, React & Interactive UI", 92, 460, "#7dd3fc", "#a78bfa", 214),
        ("AI Prompts, RAG & Automation", 87, 435, "#fb7185", "#fbbf24", 252),
        ("Kotlin, Node.js & Cloud Systems", 84, 420, "#4ade80", "#38bdf8", 290),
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
      <circle cx="155" cy="126" r="50"/>
    </clipPath>
    <clipPath id="innerBadgeClip">
      <rect x="46" y="42" width="218" height="252" rx="14"/>
    </clipPath>
    <linearGradient id="avatarRingGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fb7185"/>
      <stop offset="50%" stop-color="#fbbf24"/>
      <stop offset="100%" stop-color="#7dd3fc"/>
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
      <line x1="155" y1="0" x2="155" y2="34" stroke="#7dd3fc" stroke-width="5"/>
      <circle cx="155" cy="36" r="8" fill="#0f172a" stroke="#fb7185" stroke-width="2.5"/>
      <rect x="46" y="42" width="218" height="252" rx="14" fill="#111a2e" stroke="#38bdf8" stroke-opacity="0.55" stroke-dasharray="5 3" stroke-width="1.3"/>

      <g clip-path="url(#innerBadgeClip)">
        <circle cx="155" cy="126" r="62" fill="#38bdf8" fill-opacity="0.12"/>
        <g clip-path="url(#avatarClip)">
          {avatar_markup}
        </g>
        <g transform="translate(155, 126)">
          <circle class="ring-spin" cx="0" cy="0" r="52" stroke="url(#avatarRingGrad)" stroke-width="3" stroke-dasharray="55 18 28 16"/>
        </g>
        <circle cx="155" cy="126" r="50" stroke="#e0f2fe" stroke-opacity="0.45" stroke-width="1"/>

        <text x="155" y="200" text-anchor="middle" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="18" font-weight="800">Ajeesh I V</text>
        <circle cx="77" cy="218" r="3.8" fill="#4ade80" class="dot-live"/>
        <text x="161" y="222" text-anchor="middle" fill="#4ade80" font-family="'Fira Code', monospace" font-size="10.5" font-weight="600">AVAILABLE FOR HIRE</text>
        <text x="155" y="242" text-anchor="middle" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11.5">AI Prompt &amp; Full-Stack Dev</text>
        <rect x="80" y="256" width="150" height="22" rx="11" fill="#0f172a" stroke="#334155"/>
        <text x="155" y="271" text-anchor="middle" fill="#7dd3fc" font-family="'Fira Code', monospace" font-size="10.5">ID • NAGERCOIL • 2026</text>

        <path d="M 46,64 C 53,54 66,50 84,46 L 96,42 L 46,42 Z" fill="url(#snowCapGrad)" opacity="0.92"/>
        <path d="M 264,64 C 257,54 244,50 226,46 L 214,42 L 264,42 Z" fill="url(#snowCapGrad)" opacity="0.92"/>
        <rect class="sheen" x="46" y="42" width="85" height="260" fill="url(#holoSheen)"/>
      </g>

      <!-- Festive Santa Hat perched right on top-right rim of the portrait ring -->
      {draw_santa_hat(184, 72, scale=0.72)}
    </g>

    <text x="325" y="60" fill="#7dd3fc" font-family="'Fira Code', monospace" font-size="12.5" font-weight="600">// DEVELOPER OVERVIEW • CHRISTMAS EDITION</text>
    <text x="325" y="86" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="22" font-weight="800">Profile at a glance</text>

    <rect x="325" y="106" width="156" height="64" rx="12" fill="#131c2e" stroke="#253554" stroke-width="1.2"/>
    <text x="342" y="134" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="17" font-weight="800">@{esc(data['login'])}</text>
    <text x="342" y="155" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11.5">GitHub Handle</text>

    <rect x="497" y="106" width="156" height="64" rx="12" fill="#131c2e" stroke="#253554" stroke-width="1.2"/>
    <text x="514" y="134" fill="#4ade80" font-family="'Segoe UI', sans-serif" font-size="16.5" font-weight="800">{data['repos']} Repos • {data['stars']}★</text>
    <text x="514" y="155" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11.5">Public Proof</text>

    <rect x="669" y="106" width="156" height="64" rx="12" fill="#131c2e" stroke="#253554" stroke-width="1.2"/>
    <text x="686" y="134" fill="#fb7185" font-family="'Segoe UI', sans-serif" font-size="16.5" font-weight="800">{data['contribs']} Contribs</text>
    <text x="686" y="155" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11.5">Last 12 Months</text>

    {''.join(skill_bars)}

    <!-- Christmas Elements -->
    {draw_christmas_tree(858, 256, scale=0.62)}
    {draw_holly(828, 294, 0.92)}
    {draw_gift_box(274, 274, 20, 16, "#dc2626", "#fbbf24")}
    {draw_christmas_bells(848, 56, 0.82)}

    {falling_snow_layer(w, h, seed=505, count=30)}
    {full_snow_frame_layer(w, h, scale=1.02, show_lights=True, top_thick=13, bot_thick=13)}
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
    christmas_svg: str,
    extra_css: str,
) -> str:
    w, h = 438, 210
    css = snow_shared_css(h) + extra_css
    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    {snow_shared_defs(w, h, clip_id, 16)}
  </defs>
  <style>{css}</style>
  <g clip-path="url(#{clip_id})">
    <rect width="{w}" height="{h}" fill="url(#arcticBg)"/>
    <rect x="30" y="54" width="98" height="98" rx="12" fill="#111a2e" stroke="{accent}" stroke-opacity="0.48" stroke-width="1.2"/>
    {icon_svg}

    <circle cx="152" cy="66" r="4" fill="#4ade80"/>
    <text x="164" y="70" fill="{accent}" font-family="'Fira Code', monospace" font-size="10.2" font-weight="600">FEATURED BUILD • CLICK TO OPEN ↗</text>
    <text x="148" y="96" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="16" font-weight="800">{esc(title)}</text>
    <text x="148" y="118" fill="#cbd5e1" font-family="'Segoe UI', sans-serif" font-size="11.5">{esc(subtitle)}</text>

    <rect x="148" y="134" width="248" height="24" rx="7" fill="#131c2e" stroke="#253554"/>
    <text x="160" y="150" fill="#94a3b8" font-family="'Fira Code', monospace" font-size="10.5">{esc(stack)}</text>

    {christmas_svg}
    {falling_snow_layer(w, h, seed=seed, count=20)}
    {full_snow_frame_layer(w, h, scale=0.82, show_lights=True, top_thick=12, bot_thick=12)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def build_all_project_cards() -> dict[str, str]:
    boq_icon = """
      <g stroke="#38bdf8" stroke-opacity="0.45" stroke-width="1">
        <rect x="42" y="66" width="74" height="74" fill="none"/>
        <line x1="42" y1="98" x2="116" y2="98"/><line x1="79" y1="66" x2="79" y2="140"/>
        <rect x="48" y="72" width="24" height="20" fill="#38bdf8" fill-opacity="0.16"/>
      </g>
      <rect class="scan-y" x="40" y="68" width="78" height="3" rx="1.5" fill="#7dd3fc"/>
      <text x="79" y="124" text-anchor="middle" fill="#e0f2fe" font-family="monospace" font-size="9" font-weight="700">CAD→BOQ</text>"""
    boq_css = """
      @keyframes scanY { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(64px); } }
      .scan-y { animation: scanY 3s ease-in-out infinite; }"""

    rag_icon = """
      <line x1="54" y1="84" x2="102" y2="103" stroke="#a78bfa" stroke-width="1.4" opacity="0.6"/>
      <line x1="54" y1="122" x2="102" y2="103" stroke="#38bdf8" stroke-width="1.4" opacity="0.6"/>
      <line x1="54" y1="84" x2="54" y2="122" stroke="#f472b6" stroke-width="1.2" opacity="0.5"/>
      <circle cx="54" cy="84" r="7" fill="#1e1b4b" stroke="#a78bfa" stroke-width="1.8"/>
      <circle cx="54" cy="122" r="7" fill="#172554" stroke="#38bdf8" stroke-width="1.8"/>
      <circle class="node-p" cx="102" cy="103" r="10" fill="#311042" stroke="#fb7185" stroke-width="2"/>
      <text x="102" y="106" text-anchor="middle" fill="#f8fafc" font-family="monospace" font-size="8" font-weight="700">AI</text>"""
    rag_css = """
      @keyframes nodeP { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.18); } }
      .node-p { animation: nodeP 2.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }"""

    rt_icon = """
      <rect x="42" y="70" width="52" height="18" rx="6" fill="#0f766e" stroke="#2dd4bf" stroke-width="1.2"/>
      <rect x="66" y="96" width="52" height="18" rx="6" fill="#1e3a8a" stroke="#38bdf8" stroke-width="1.2"/>
      <rect class="msg-pop" x="42" y="122" width="60" height="18" rx="6" fill="#312e81" stroke="#a78bfa" stroke-width="1.2"/>
      <circle cx="54" cy="131" r="2.2" fill="#e0f2fe"/><circle cx="62" cy="131" r="2.2" fill="#e0f2fe"/><circle cx="70" cy="131" r="2.2" fill="#e0f2fe"/>"""
    rt_css = """
      @keyframes msgPop { 0%, 100% { opacity: 0.55; transform: translateY(2px); } 50% { opacity: 1; transform: translateY(-2px); } }
      .msg-pop { animation: msgPop 2.1s ease-in-out infinite; }"""

    wf_icon = """
      <path id="wfLine" d="M 46,128 L 70,82 L 94,114 L 112,78" stroke="#4ade80" stroke-width="2" fill="none" stroke-linecap="round"/>
      <circle cx="46" cy="128" r="5" fill="#064e3b" stroke="#4ade80" stroke-width="1.5"/>
      <circle cx="70" cy="82" r="5" fill="#064e3b" stroke="#4ade80" stroke-width="1.5"/>
      <circle cx="94" cy="114" r="5" fill="#064e3b" stroke="#4ade80" stroke-width="1.5"/>
      <circle cx="112" cy="78" r="5" fill="#064e3b" stroke="#4ade80" stroke-width="1.5"/>
      <circle r="3.5" fill="#fef08a">
        <animateMotion dur="2.4s" repeatCount="indefinite"><mpath href="#wfLine"/></animateMotion>
      </circle>"""

    return {
        "project-boq.svg": build_project_card(
            601, "pBoqClip", "BOQ-from-CAD Engine", "Automated BOQ extraction from CAD geometry",
            "Python • CAD Parsing • Cost AI", "#38bdf8", boq_icon,
            draw_candy_cane(396, 166, 0.9) + draw_christmas_bells(36, 178, 0.72), boq_css
        ),
        "project-rag.svg": build_project_card(
            602, "pRagClip", "RAG Platform & AI Agent", "Privacy-first semantic retrieval & LLM engine",
            "Python • Vector RAG • Next.js", "#a78bfa", rag_icon,
            draw_holly(394, 182, 0.95) + draw_gift_box(26, 172, 18, 14, "#0284c7", "#fbbf24"), rag_css
        ),
        "project-realtime.svg": build_project_card(
            603, "pRtClip", "Realtime Collab & Chat", "Encrypted live sync & modern messaging UI",
            "Next.js • TypeScript • Tailwind", "#2dd4bf", rt_icon,
            draw_gift_box(388, 172, 20, 16, "#e11d48", "#fbbf24") + draw_candy_cane(34, 166, 0.8), rt_css
        ),
        "project-workflow.svg": build_project_card(
            604, "pWfClip", "Kotlin Workflow & ERP", "Android automation & smart task reminders",
            "Kotlin • TypeScript • Automation", "#4ade80", wf_icon,
            draw_christmas_tree(398, 166, scale=0.48) + draw_holly(38, 182, 0.9), ""
        ),
    }


def build_activity_bar(data: dict[str, Any]) -> str:
    w, h = 900, 290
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
    bar_base_y = 160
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
        ry = 76 + idx * 34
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
      <rect x="40" y="76" width="554" height="92" rx="10"/>
    </clipPath>
    <linearGradient id="eqMidGrad" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#0284c7"/>
      <stop offset="100%" stop-color="#7dd3fc"/>
    </linearGradient>
    <linearGradient id="eqHighGrad" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="55%" stop-color="#fb7185"/>
      <stop offset="100%" stop-color="#fbbf24"/>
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

    <circle cx="52" cy="52" r="4.5" fill="#4ade80" class="live-dot"/>
    <text x="65" y="56" fill="#f8fafc" font-family="'Fira Code', monospace" font-size="13" font-weight="700">LIVE REPOSITORY ACTIVITY BAR</text>
    <rect x="330" y="41" width="276" height="22" rx="11" fill="#131c2e" stroke="#2dd4bf" stroke-opacity="0.5"/>
    <text x="468" y="56" text-anchor="middle" fill="#5eead4" font-family="'Fira Code', monospace" font-size="10.5">CONNECTED: Ajeesh-iv/Ajeesh-iv • main</text>
    <text x="854" y="56" text-anchor="end" fill="#94a3b8" font-family="'Fira Code', monospace" font-size="10.5">Synced {esc(data['updated_utc'])}</text>

    <rect x="40" y="76" width="554" height="106" rx="10" fill="#0d1526" stroke="#1e293b" stroke-width="1.2"/>
    <line x1="48" y1="112" x2="586" y2="112" stroke="#1e293b" stroke-dasharray="3 4" stroke-width="0.8"/>
    <line x1="48" y1="136" x2="586" y2="136" stroke="#1e293b" stroke-dasharray="3 4" stroke-width="0.8"/>
    <g clip-path="url(#eqZoneClip)">
      {''.join(bars_svg)}
      <rect class="eq-scan" x="40" y="76" width="76" height="92" fill="url(#scanGlow)"/>
    </g>
    <text x="50" y="176" fill="#64748b" font-family="'Fira Code', monospace" font-size="9.5">30 DAYS AGO</text>
    <text x="317" y="176" text-anchor="middle" fill="#7dd3fc" font-family="'Fira Code', monospace" font-size="9.5">LAST 30-DAY CONTRIBUTION PULSE ({data['contribs']} YEARLY)</text>
    <text x="584" y="176" text-anchor="end" fill="#4ade80" font-family="'Fira Code', monospace" font-size="9.5">TODAY</text>

    <text x="608" y="71" fill="#c4b5fd" font-family="'Fira Code', monospace" font-size="10.5" font-weight="700">RECENT REPO PUSHES</text>
    {''.join(recent_cards)}

    <!-- Bottom: Connected Commit & Push Sync Rail with Santa Gift Sleigh Packet -->
    <rect x="40" y="198" width="820" height="58" rx="11" fill="#111a2e" stroke="#253554" stroke-width="1.2"/>
    <text x="58" y="218" fill="#bae6fd" font-family="'Fira Code', monospace" font-size="10.5" font-weight="700">AUTO-SYNC PIPELINE (EASY COMMIT &amp; PUSH)</text>
    <text x="842" y="218" text-anchor="end" fill="#4ade80" font-family="'Fira Code', monospace" font-size="10.5">● WORKFLOW ACTIVE</text>

    <line x1="66" y1="238" x2="742" y2="238" stroke="#1e293b" stroke-width="4" stroke-linecap="round"/>
    <line x1="66" y1="238" x2="742" y2="238" stroke="#fb7185" stroke-opacity="0.4" stroke-width="2" stroke-dasharray="6 6"/>
    <!-- Animated Festive Gift-Sleigh Packet -->
    <g class="pkt-run" transform="translate(66, 238)">
      <path d="M -8,3 Q 0,6 9,2 L 7,-2 L -6,-2 Z" fill="#dc2626"/>
      <rect x="-4" y="-6" width="7" height="5" rx="1" fill="#fbbf24"/>
      <circle cx="9" cy="0" r="2" fill="#fef08a"/>
    </g>

    <circle cx="66" cy="238" r="5" fill="#38bdf8"/><text x="77" y="242" fill="#e2e8f0" font-family="monospace" font-size="10">Workspace</text>
    <circle cx="230" cy="238" r="5" fill="#a78bfa"/><text x="241" y="242" fill="#e2e8f0" font-family="monospace" font-size="10">git commit</text>
    <circle cx="400" cy="238" r="5" fill="#fb7185"/><text x="411" y="242" fill="#e2e8f0" font-family="monospace" font-size="10">git push</text>
    <circle cx="566" cy="238" r="5" fill="#fbbf24"/><text x="577" y="242" fill="#e2e8f0" font-family="monospace" font-size="10">GH Actions</text>
    <circle cx="742" cy="238" r="5" fill="#4ade80"/><text x="753" y="242" fill="#4ade80" font-family="monospace" font-size="10" font-weight="700">Live SVG</text>

    {draw_christmas_bells(868, 178, 0.78)}
    {draw_gift_box(16, 250, 18, 14, "#dc2626", "#fbbf24")}
    {falling_snow_layer(w, h, seed=707, count=28)}
    {full_snow_frame_layer(w, h, scale=1.02, show_lights=True, top_thick=13, bot_thick=13)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def build_stats_hud(data: dict[str, Any]) -> str:
    w, h = 900, 290
    css = snow_shared_css(h) + """
    @keyframes donutTurn {
      from { transform: rotate(-90deg); }
      to   { transform: rotate(270deg); }
    }
    @keyframes ringGlow {
      0%, 100% { stroke-opacity: 0.72; }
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
        ry = 110 + idx * 28
        lang_rows.append(
            f'<circle cx="48" cy="{ry}" r="4.5" fill="{lcol}"/>'
            f'<text x="60" y="{ry+4}" fill="#e2e8f0" font-family="\'Segoe UI\', sans-serif" font-size="11.5" font-weight="600">{esc(lname)}</text>'
            f'<text x="176" y="{ry+4}" text-anchor="end" fill="#94a3b8" font-family="\'Fira Code\', monospace" font-size="11">{pct:.1f}%</text>'
        )

    trophy_icons = [
        '<path d="M -7,-7 H 7 V -2 A 7,7 0 0,1 -7,-2 Z M -10,-6 H -7 V -2 Q -10,-2 -10,-6 Z M 7,-6 H 10 Q 10,-2 7,-2 Z M 0,5 V 9 M -4,9 H 4" stroke="#fbbf24" stroke-width="1.6" fill="none" stroke-linecap="round"/>',
        '<polygon points="0,-9 2.6,-3 9,-2.5 4,1.8 5.6,8 0,4.6 -5.6,8 -4,1.8 -9,-2.5 -2.6,-3" fill="#fbbf24"/>',
        '<path d="M 0,-8 L 0,8 M -7,-4 L 7,4 M -7,4 L 7,-4" stroke="#7dd3fc" stroke-width="2" stroke-linecap="round"/><circle cx="0" cy="0" r="2.2" fill="#ffffff"/>',
        '<polygon points="0,-9 -7,0 7,0" fill="#16a34a"/><polygon points="0,-3 -9,7 9,7" fill="#15803d"/><circle cx="0" cy="-9" r="2" fill="#fbbf24"/>',
    ]

    trophies = [
        (trophy_icons[0], "20+ Repos", f"{data['repos']} Public", "#fbbf24"),
        (trophy_icons[1], "Star Magnet", f"{data['stars']} Stars", "#fb7185"),
        (trophy_icons[2], "Winter Code", f"{data['contribs']} Contribs", "#7dd3fc"),
        (trophy_icons[3], "Xmas Builder", "6+ Stacks", "#4ade80"),
    ]
    trophy_svg = []
    for idx, (icon, title, sub, col) in enumerate(trophies):
        tx = 626 + (idx % 2) * 124
        ty = 92 + (idx // 2) * 86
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

    <rect x="34" y="44" width="286" height="214" rx="13" fill="#0d1526" stroke="#1e293b"/>
    <text x="50" y="70" fill="#7dd3fc" font-family="'Fira Code', monospace" font-size="12" font-weight="700">MOST USED LANGUAGES</text>
    {''.join(lang_rows)}
    <g transform="translate(252, 160)">
      <circle cx="0" cy="0" r="{r}" stroke="#1e293b" stroke-width="12" fill="none"/>
      <g class="donut-rot">{''.join(donut_segs)}</g>
      <text x="0" y="4" text-anchor="middle" fill="#f8fafc" font-family="'Fira Code', monospace" font-size="11" font-weight="700">STACK</text>
    </g>

    <rect x="334" y="44" width="268" height="214" rx="13" fill="#0d1526" stroke="#1e293b"/>
    <text x="468" y="70" text-anchor="middle" fill="#c4b5fd" font-family="'Fira Code', monospace" font-size="12" font-weight="700">CONTRIBUTION TELEMETRY</text>

    <!-- Evergreen Wreath Ring + Red Bow around Telemetry -->
    <circle cx="468" cy="146" r="52" stroke="#14532d" stroke-width="10" fill="none"/>
    <circle class="ring-gl" cx="468" cy="146" r="52" stroke="#4ade80" stroke-width="6" stroke-dasharray="240 327" stroke-linecap="round" transform="rotate(-90 468 146)" fill="none"/>
    {draw_holly(468, 93, 0.85)}
    <text x="468" y="144" text-anchor="middle" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="26" font-weight="800">{data['contribs']}</text>
    <text x="468" y="162" text-anchor="middle" fill="#7dd3fc" font-family="'Fira Code', monospace" font-size="10.5">CONTRIBS / YR</text>

    <text x="388" y="226" text-anchor="middle" fill="#4ade80" font-family="'Segoe UI', sans-serif" font-size="15" font-weight="800">{data['active_days']}</text>
    <text x="388" y="241" text-anchor="middle" fill="#94a3b8" font-family="sans-serif" font-size="10">Active Days</text>
    <text x="468" y="226" text-anchor="middle" fill="#fb7185" font-family="'Segoe UI', sans-serif" font-size="15" font-weight="800">{data['longest_streak']}d</text>
    <text x="468" y="241" text-anchor="middle" fill="#94a3b8" font-family="sans-serif" font-size="10">Best Streak</text>
    <text x="548" y="226" text-anchor="middle" fill="#fbbf24" font-family="'Segoe UI', sans-serif" font-size="15" font-weight="800">{data['followers']}</text>
    <text x="548" y="241" text-anchor="middle" fill="#94a3b8" font-family="sans-serif" font-size="10">Followers</text>

    <rect x="614" y="44" width="252" height="214" rx="13" fill="#0d1526" stroke="#1e293b"/>
    <text x="740" y="70" text-anchor="middle" fill="#5eead4" font-family="'Fira Code', monospace" font-size="12" font-weight="700">WINTER CHRISTMAS TROPHIES</text>
    {''.join(trophy_svg)}

    {draw_candy_cane(872, 232, 0.85)}
    {draw_gift_box(14, 248, 18, 14, "#16a34a", "#fbbf24")}
    {falling_snow_layer(w, h, seed=808, count=28)}
    {full_snow_frame_layer(w, h, scale=1.02, show_lights=True, top_thick=13, bot_thick=13)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def load_raw_snake_svg() -> str:
    """Fetch Platane/snk SVG from output branch (raw URL or local git object)."""
    urls = [
        f"https://raw.githubusercontent.com/{USERNAME}/{USERNAME}/output/github-contribution-grid-snake-dark.svg",
    ]
    for u in urls:
        try:
            txt = fetch_text(u)
            if "<rect" in txt and "@keyframes" in txt:
                return txt
        except Exception:
            pass
    try:
        out = subprocess.check_output(
            ["git", "show", "origin/output:github-contribution-grid-snake-dark.svg"],
            cwd=str(ROOT_DIR),
            text=True,
            timeout=8,
        )
        if "<rect" in out:
            return out
    except Exception:
        pass
    return ""


def build_winter_snake(data: dict[str, Any]) -> str:
    w, h = 900, 275
    css = snow_shared_css(h)
    raw_snk = load_raw_snake_svg()

    snk_style = ""
    snk_body = ""
    if raw_snk:
        m_style = re.search(r"<style>(.*?)</style>", raw_snk, re.S)
        m_rects = re.search(r"</style>\s*(.*)\s*</svg>", raw_snk, re.S)
        if m_style and m_rects:
            snk_style = m_style.group(1)
            # Recolor contribution grid into frosty ice-blue & snow-white, and Santa-red snake
            winter_vars = (
                ":root{--cb:#0b1324;--cs:#7dd3fc;--ce:#0f192d;--c0:#132038;"
                "--c1:#0c4a6e;--c2:#0284c7;--c3:#38bdf8;--c4:#e0f2fe}"
            )
            snk_style = re.sub(r":root\{[^}]+\}", winter_vars, snk_style, count=1)
            snk_style += (
                ".s.s0{fill:#ef4444 !important;stroke:#fef08a;stroke-width:1px;}"
                ".s.s1{fill:#ffffff !important;}"
                ".s.s2{fill:#7dd3fc !important;}"
                ".s.s3{fill:#38bdf8 !important;}"
            )
            snk_body = m_rects.group(1)

    if not snk_body:
        # Fallback winter grid & animated snake if raw snake SVG unavailable
        cells = []
        for col in range(52):
            for row in range(7):
                lvl_col = "#132038" if (col + row) % 5 else "#38bdf8"
                cells.append(f'<rect x="{col*16}" y="{row*16}" width="12" height="12" rx="2" fill="{lvl_col}"/>')
        snk_style += (
            "@keyframes fbSnake{0%{transform:translate(0px,0px)}50%{transform:translate(760px,48px)}100%{transform:translate(0px,0px)}}"
            ".fb-s{animation:fbSnake 14s linear infinite;}"
        )
        snk_body = "".join(cells) + '<rect class="fb-s" x="0" y="0" width="16" height="14" rx="4" fill="#ef4444"/>'

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>{snow_shared_defs(w, h, "winSnkClip", 16)}</defs>
  <style>{css}\n{snk_style}</style>
  <g clip-path="url(#winSnkClip)">
    <rect width="{w}" height="{h}" fill="url(#arcticBg)"/>

    <!-- Header -->
    <circle cx="50" cy="48" r="4.5" fill="#ef4444"/>
    <text x="64" y="52" fill="#e0f2fe" font-family="'Fira Code', monospace" font-size="12.5" font-weight="700">WINTER CHRISTMAS CONTRIBUTION SNAKE</text>
    <text x="854" y="52" text-anchor="end" fill="#7dd3fc" font-family="'Fira Code', monospace" font-size="10.5">SANTA SNAKE • ICE COMMITS ({data['contribs']}/YR)</text>

    <!-- Frozen Contribution Arena -->
    <rect x="28" y="64" width="844" height="174" rx="12" fill="#0b1222" stroke="#1e293b" stroke-width="1.2"/>
    <g transform="translate(46, 86) scale(0.93)">
      {snk_body}
    </g>

    <!-- Christmas Decorations in Lower Corners -->
    {draw_christmas_tree(44, 212, scale=0.46)}
    {draw_gift_box(64, 230, 18, 14, "#dc2626", "#fbbf24")}
    {draw_christmas_bells(446, 48, 0.72)}
    {draw_candy_cane(852, 216, 0.82)}
    {draw_gift_box(822, 230, 18, 14, "#16a34a", "#fb7185")}

    {falling_snow_layer(w, h, seed=909, count=28)}
    {full_snow_frame_layer(w, h, scale=1.02, show_lights=True, top_thick=13, bot_thick=13)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#iceBorder)" stroke-width="1.5"/>
</svg>"""


def build_footer_snow() -> str:
    w, h = 900, 185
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
      <stop offset="50%" stop-color="#fb7185" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="#4ade80" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>{css}</style>
  <g clip-path="url(#footClip)">
    <rect width="{w}" height="{h}" fill="url(#arcticBg)"/>
    <path class="f-glow" d="M 0,115 Q 230,40 460,102 T 900,65 L 900,185 L 0,185 Z" fill="url(#footAurora)"/>
    <path d="M 0,148 Q 210,122 450,146 T 900,136 L 900,185 L 0,185 Z" fill="#132038"/>

    <!-- Cozy Snowy Christmas Houses + Pine Trees -->
    {draw_christmas_tree(88, 124, scale=0.88)}
    {draw_gift_box(122, 144, 20, 16, "#dc2626", "#fbbf24")}
    {draw_christmas_bells(450, 48, 0.78)}
    <g transform="translate(730, 116)">
      <rect x="0" y="16" width="38" height="28" fill="#1e293b"/>
      <polygon points="-5,16 19,-2 43,16" fill="#e0f2fe"/>
      <rect x="8" y="24" width="9" height="9" rx="1" fill="#fde047"/>
      <rect x="22" y="24" width="9" height="9" rx="1" fill="#fde047"/>
    </g>
    {draw_christmas_tree(812, 124, scale=0.9)}

    <text x="450" y="84" text-anchor="middle" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="19" font-weight="700">"Always learning, always building."</text>
    <text x="450" y="110" text-anchor="middle" fill="#fecdd3" font-family="'Fira Code', monospace" font-size="12">MERRY CHRISTMAS &amp; HAPPY CODING • AJEESH I V • WINTER 2026</text>

    {falling_snow_layer(w, h, seed=1010, count=32)}
    {full_snow_frame_layer(w, h, scale=1.02, show_lights=True, top_thick=13, bot_thick=14)}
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
        "winter-snake.svg": build_winter_snake(data),
        "footer-snow.svg": build_footer_snow(),
    }
    outputs.update(build_all_project_cards())

    for fname, content in outputs.items():
        target = ASSETS_DIR / fname
        target.write_text(content, encoding="utf-8")
        print(f"Generated {target.relative_to(ROOT_DIR)} ({len(content.encode('utf-8'))} bytes)")


if __name__ == "__main__":
    main()
