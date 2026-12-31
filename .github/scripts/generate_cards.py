#!/usr/bin/env python3
"""Generate fully animated, 2027 New Year celebration GitHub profile SVGs for Ajeesh-iv."""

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
    "repos": 25,
    "stars": 26,
    "forks": 0,
    "followers": 3,
    "contribs": 119,
    "active_days": 25,
    "longest_streak": 4,
    "current_streak": 4,
    "last_30_days": [
        ("2026-12-01", 0), ("2026-12-02", 0), ("2026-12-03", 0), ("2026-12-04", 2),
        ("2026-12-05", 0), ("2026-12-06", 0), ("2026-12-07", 0), ("2026-12-08", 0),
        ("2026-12-09", 4), ("2026-12-10", 0), ("2026-12-11", 4), ("2026-12-12", 0),
        ("2026-12-13", 0), ("2026-12-14", 0), ("2026-12-15", 4), ("2026-12-16", 2),
        ("2026-12-17", 0), ("2026-12-18", 1), ("2026-12-19", 1), ("2026-12-20", 4),
        ("2026-12-21", 1), ("2026-12-22", 1), ("2026-12-23", 1), ("2026-12-24", 4),
        ("2026-12-25", 5), ("2026-12-26", 4), ("2026-12-27", 4), ("2026-12-28", 5),
        ("2026-12-29", 3), ("2026-12-30", 19),
    ],
    "top_langs": [
        ("TypeScript", 47.2, "#38bdf8"),
        ("Kotlin", 27.9, "#a78bfa"),
        ("JavaScript", 10.0, "#fbbf24"),
        ("HTML", 7.7, "#fb7185"),
        ("CSS", 2.9, "#2dd4bf"),
        ("Python", 2.5, "#4ade80"),
    ],
    "recent_repos": [
        {"name": "personal-dev-hub", "lang": "Python", "pushed": "Dec 31", "desc": "Personal AI & Dev Command Hub"},
        {"name": "Ajeesh-iv", "lang": "PowerShell", "pushed": "Dec 31", "desc": "New Year 2027 Profile"},
        {"name": "can-ai-cook", "lang": "TypeScript", "pushed": "Dec 28", "desc": "Fridge to Fork AI App"},
    ],
    "updated_utc": "Dec 31 UTC",
}

LANG_COLORS = {
    "TypeScript": "#38bdf8",
    "Kotlin": "#a78bfa",
    "JavaScript": "#fbbf24",
    "HTML": "#fb7185",
    "CSS": "#2dd4bf",
    "Python": "#4ade80",
    "PowerShell": "#60a5fa",
}


def fetch_json(url: str) -> Any:
    headers = {
        "User-Agent": "Ajeesh-Profile-Generator/2.0",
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


def ny_shared_defs(w: int, h: int, clip_id: str = "cardClip", rx: int = 16) -> str:
    return f"""
    <clipPath id="{clip_id}">
      <rect x="0" y="0" width="{w}" height="{h}" rx="{rx}"/>
    </clipPath>
    <linearGradient id="nyBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#060914"/>
      <stop offset="52%" stop-color="#0c1328"/>
      <stop offset="100%" stop-color="#111630"/>
    </linearGradient>
    <linearGradient id="nyGoldBorder" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.72"/>
      <stop offset="50%" stop-color="#38bdf8" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#f472b6" stop-opacity="0.65"/>
    </linearGradient>
    <linearGradient id="nyTopTrim" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.28"/>
      <stop offset="25%" stop-color="#fef08a" stop-opacity="0.16"/>
      <stop offset="50%" stop-color="#38bdf8" stop-opacity="0.18"/>
      <stop offset="75%" stop-color="#f472b6" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#fbbf24" stop-opacity="0.28"/>
    </linearGradient>
    <linearGradient id="nyBotTrim" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.32"/>
      <stop offset="50%" stop-color="#a78bfa" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.32"/>
    </linearGradient>
    <radialGradient id="sparkGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fef08a" stop-opacity="0.95"/>
      <stop offset="55%" stop-color="#fbbf24" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="#fbbf24" stop-opacity="0"/>
    </radialGradient>"""


def ny_shared_css(h: int) -> str:
    travel = h + 34
    mid = travel // 2
    return f"""
    @keyframes confettiFallA {{
      0%   {{ transform: translate(0px, -18px); opacity: 0; }}
      12%  {{ opacity: 0.92; }}
      50%  {{ transform: translate(14px, {mid}px); opacity: 0.85; }}
      88%  {{ opacity: 0.9; }}
      100% {{ transform: translate(-10px, {travel}px); opacity: 0; }}
    }}
    @keyframes confettiFallB {{
      0%   {{ transform: translate(0px, -18px); opacity: 0; }}
      12%  {{ opacity: 0.84; }}
      50%  {{ transform: translate(-14px, {mid}px); opacity: 0.78; }}
      88%  {{ opacity: 0.82; }}
      100% {{ transform: translate(10px, {travel}px); opacity: 0; }}
    }}
    @keyframes confettiSpin {{
      from {{ transform: rotate(0deg); }}
      to   {{ transform: rotate(360deg); }}
    }}
    @keyframes starTwinkle {{
      0%, 100% {{ opacity: 0.28; transform: scale(0.72); }}
      50%      {{ opacity: 1; transform: scale(1.22); }}
    }}
    @keyframes fwBurst {{
      0%   {{ transform: scale(0.22); opacity: 0; }}
      18%  {{ transform: scale(0.95); opacity: 1; }}
      65%  {{ transform: scale(1.18); opacity: 0.78; }}
      100% {{ transform: scale(1.32); opacity: 0; }}
    }}
    @keyframes bulbGlowA {{
      0%, 100% {{ opacity: 0.45; }}
      50%      {{ opacity: 1; }}
    }}
    @keyframes bulbGlowB {{
      0%, 100% {{ opacity: 1; }}
      50%      {{ opacity: 0.42; }}
    }}
    .cf-a {{ animation: confettiFallA var(--d, 7.5s) linear var(--dl, 0s) infinite; }}
    .cf-b {{ animation: confettiFallB var(--d, 9.2s) linear var(--dl, 0s) infinite; }}
    .cf-spin {{ animation: confettiSpin 4.5s linear infinite; transform-origin: 0px 0px; }}
    .twinkle {{ animation: starTwinkle 2.6s ease-in-out var(--dl, 0s) infinite; transform-box: fill-box; transform-origin: center; }}
    .fw-burst {{ animation: fwBurst var(--d, 3.6s) ease-out var(--dl, 0s) infinite; transform-origin: 0px 0px; }}
    .bulb-a {{ animation: bulbGlowA 2.0s ease-in-out var(--dl, 0s) infinite; }}
    .bulb-b {{ animation: bulbGlowB 2.0s ease-in-out var(--dl, 0s) infinite; }}"""


def celebration_particles_layer(w: int, h: int, seed: int, count: int = 28) -> str:
    """Drifting golden/neon confetti ribbons, 4-point sparkles, and stardust."""
    rng = random.Random(seed)
    colors = ["#fbbf24", "#fef08a", "#38bdf8", "#f472b6", "#a78bfa", "#4ade80"]
    parts: list[str] = ['<g class="ny-particles" pointer-events="none">']
    for i in range(count):
        x = rng.randint(16, max(17, w - 16))
        dur = rng.uniform(5.4, 10.6)
        delay = -rng.uniform(0.0, dur)
        cls = "cf-a" if i % 2 == 0 else "cf-b"
        col = colors[i % len(colors)]
        if i % 4 == 0:
            # Tilted spinning confetti ribbon
            cw = rng.uniform(4.2, 6.2)
            ch = rng.uniform(2.0, 3.0)
            parts.append(
                f'<g class="{cls}" style="--d:{dur:.2f}s;--dl:{delay:.2f}s;" opacity="0.78">'
                f'<g transform="translate({x},0)">'
                f'<g class="cf-spin">'
                f'<rect x="{-cw/2:.1f}" y="{-ch/2:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="1" fill="{col}"/>'
                f'</g></g></g>'
            )
        elif i % 3 == 0:
            # Sparkling New Year star
            s = rng.uniform(3.2, 4.8)
            parts.append(
                f'<g class="{cls}" style="--d:{dur:.2f}s;--dl:{delay:.2f}s;" opacity="0.82">'
                f'<g transform="translate({x},0)">'
                f'<path d="M 0,{-s:.1f} L {s*0.28:.1f},{-s*0.28:.1f} L {s:.1f},0 L {s*0.28:.1f},{s*0.28:.1f} '
                f'L 0,{s:.1f} L {-s*0.28:.1f},{s*0.28:.1f} L {-s:.1f},0 L {-s*0.28:.1f},{-s*0.28:.1f} Z" fill="{col}"/>'
                f'</g></g>'
            )
        else:
            r = rng.uniform(1.3, 2.3)
            op = rng.uniform(0.45, 0.85)
            parts.append(
                f'<g class="{cls}" style="--d:{dur:.2f}s;--dl:{delay:.2f}s;">'
                f'<circle cx="{x}" cy="0" r="{r:.1f}" fill="{col}" opacity="{op:.2f}"/>'
                f'</g>'
            )
    parts.append("</g>")
    return "\n  ".join(parts)


def draw_firework(cx: int, cy: int, col1: str = "#fbbf24", col2: str = "#38bdf8", scale: float = 1.0, delay: float = 0.0, dur: float = 3.6) -> str:
    """Animated starburst firework flower with staggered negative delay."""
    rays = []
    for k in range(12):
        ang = k * 30
        rad = math.radians(ang)
        r_in = 5
        r_out = 22 if k % 2 == 0 else 16
        c = col1 if k % 2 == 0 else col2
        x1, y1 = r_in * math.cos(rad), r_in * math.sin(rad)
        x2, y2 = r_out * math.cos(rad), r_out * math.sin(rad)
        rays.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="1.9" fill="{c}"/>'
        )
    return (
        f'<g transform="translate({cx},{cy}) scale({scale:.2f})" pointer-events="none">'
        f'<g class="fw-burst" style="--d:{dur:.2f}s;--dl:{delay:.2f}s;">'
        f'<circle cx="0" cy="0" r="14" fill="url(#sparkGlow)" opacity="0.35"/>'
        f'{"".join(rays)}'
        f'<circle cx="0" cy="0" r="2.6" fill="#ffffff"/>'
        f'</g></g>'
    )


def newyear_frame_layer(
    w: int,
    h: int,
    scale: float = 1.0,
    show_lights: bool = True,
    top_thick: float = 10.0,
    bot_thick: float = 10.0,
) -> str:
    """Render celebratory 2027 golden-frost top & bottom ribbons, corner star flares, and glowing party lights."""
    steps = max(8, w // 72)
    dx = w / steps
    top_pts = []
    bot_pts = []
    for i in range(steps + 1):
        x = i * dx
        edge_dist = min(x, w - x)
        corner_boost = max(0.0, 1.0 - edge_dist / (90.0 * scale))
        ty = top_thick + corner_boost * (13.0 * scale) + math.sin(i * 1.4) * 2.5
        by = h - (bot_thick + corner_boost * (13.0 * scale) + math.cos(i * 1.35) * 2.5)
        top_pts.append((x, ty))
        bot_pts.append((x, by))

    def wave_path(pts: list[tuple[float, float]], base_y: float) -> str:
        d = [f"M 0,{base_y:.1f} L {pts[0][0]:.1f},{pts[0][1]:.1f}"]
        for idx in range(len(pts) - 1):
            x0, y0 = pts[idx]
            x1, y1 = pts[idx + 1]
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            d.append(f"Q {x0:.1f},{y0:.1f} {mx:.1f},{my:.1f}")
        d.append(f"L {pts[-1][0]:.1f},{pts[-1][1]:.1f} L {w},{base_y:.1f} Z")
        return " ".join(d)

    def crest_path(pts: list[tuple[float, float]]) -> str:
        d = [f"M {pts[0][0]:.1f},{pts[0][1]:.1f}"]
        for idx in range(len(pts) - 1):
            x0, y0 = pts[idx]
            x1, y1 = pts[idx + 1]
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            d.append(f"Q {x0:.1f},{y0:.1f} {mx:.1f},{my:.1f}")
        d.append(f"L {pts[-1][0]:.1f},{pts[-1][1]:.1f}")
        return " ".join(d)

    lights_svg = ""
    if show_lights:
        wire_pts = []
        bulbs = []
        bulb_colors = ["#fbbf24", "#38bdf8", "#f472b6", "#fef08a", "#4ade80"]
        n_bulbs = max(6, w // 48)
        bx_step = (w - 84) / n_bulbs
        for k in range(n_bulbs + 1):
            bx = 42 + k * bx_step
            sag = 4.2 * abs(math.sin(k * 0.9))
            by = top_thick + 5.0 + sag
            wire_pts.append((bx, by))
            if k < n_bulbs:
                col = bulb_colors[k % len(bulb_colors)]
                cls = "bulb-a" if k % 2 == 0 else "bulb-b"
                dl = -0.35 * (k % 5)
                bulbs.append(
                    f'<line x1="{bx:.1f}" y1="{by:.1f}" x2="{bx:.1f}" y2="{by+3.5:.1f}" stroke="#64748b" stroke-width="1"/>'
                    f'<circle class="{cls}" style="--dl:{dl:.2f}s" cx="{bx:.1f}" cy="{by+5.5:.1f}" r="5.0" fill="{col}" opacity="0.25"/>'
                    f'<circle class="{cls}" style="--dl:{dl:.2f}s" cx="{bx:.1f}" cy="{by+5.5:.1f}" r="2.5" fill="{col}"/>'
                )
        wire_d = "M " + " L ".join(f"{px:.1f},{py:.1f}" for px, py in wire_pts)
        lights_svg = (
            f'<path d="{wire_d}" stroke="#475569" stroke-width="1.1" fill="none" opacity="0.85"/>'
            + "".join(bulbs)
        )

    return f"""
  <g class="ny-frame" pointer-events="none">
    <path d="{wave_path(top_pts, 0)}" fill="url(#nyTopTrim)"/>
    <path d="{crest_path(top_pts)}" stroke="#fbbf24" stroke-opacity="0.45" stroke-width="1.2" fill="none"/>
    {lights_svg}

    <path d="{wave_path(bot_pts, h)}" fill="url(#nyBotTrim)"/>
    <path d="{crest_path(bot_pts)}" stroke="#fbbf24" stroke-opacity="0.45" stroke-width="1.2" fill="none"/>

    <path class="twinkle" style="--dl:-0.4s" d="M 24,{h-9} L 24,{h-17} M 20,{h-13} L 28,{h-13}" stroke="#fef08a" stroke-width="1.4" stroke-linecap="round"/>
    <path class="twinkle" style="--dl:-1.3s" d="M {w-24},{h-9} L {w-24},{h-17} M {w-28},{h-13} L {w-20},{h-13}" stroke="#fef08a" stroke-width="1.4" stroke-linecap="round"/>
  </g>"""


def draw_midnight_clock(cx: int, cy: int, scale: float = 1.0) -> str:
    """Animated midnight 12:00 clock with golden Roman/tick dial and 2027 banner."""
    ticks = []
    for k in range(12):
        ang = math.radians(k * 30 - 90)
        r1 = 27 if k % 3 == 0 else 29
        r2 = 33
        ticks.append(
            f'<line x1="{r1*math.cos(ang):.1f}" y1="{r1*math.sin(ang):.1f}" '
            f'x2="{r2*math.cos(ang):.1f}" y2="{r2*math.sin(ang):.1f}" '
            f'stroke="#fbbf24" stroke-width="{2.2 if k % 3 == 0 else 1.2}" stroke-linecap="round"/>'
        )
    return f"""
  <g transform="translate({cx},{cy}) scale({scale:.2f})">
    <circle cx="0" cy="0" r="44" fill="#fbbf24" opacity="0.12"/>
    <circle cx="0" cy="0" r="37" fill="#0f172a" stroke="#fbbf24" stroke-width="2.6"/>
    <circle cx="0" cy="0" r="33" fill="none" stroke="#38bdf8" stroke-opacity="0.35" stroke-width="1"/>
    {''.join(ticks)}
    <!-- 12:00 Golden Hands -->
    <line x1="0" y1="2" x2="0" y2="-19" stroke="#fef08a" stroke-width="3" stroke-linecap="round"/>
    <line x1="0" y1="2" x2="0" y2="-25" stroke="#38bdf8" stroke-width="2" stroke-linecap="round"/>
    <circle cx="0" cy="0" r="3.5" fill="#fbbf24"/>
    <text x="0" y="18" text-anchor="middle" fill="#fef08a" font-family="'Fira Code', monospace" font-size="9.5" font-weight="800">12:00</text>
    <!-- 2027 Ribbon Underneath -->
    <rect x="-28" y="42" width="56" height="17" rx="8.5" fill="#1e293b" stroke="#fbbf24" stroke-width="1.2"/>
    <text x="0" y="54" text-anchor="middle" fill="#fbbf24" font-family="'Fira Code', monospace" font-size="10.5" font-weight="800">2027</text>
  </g>"""


def draw_champagne_toast(cx: int, cy: int, scale: float = 1.0) -> str:
    """Clinking golden champagne flutes with rising sparkles."""
    return f"""
  <g transform="translate({cx},{cy}) scale({scale:.2f})">
    <!-- Left Flute tilted right -->
    <g transform="translate(-11, 2) rotate(13)">
      <path d="M -7,-22 L 7,-22 L 5,2 Q 0,9 -5,2 Z" fill="#fef08a" fill-opacity="0.24" stroke="#fef08a" stroke-width="1.5"/>
      <path d="M -5.5,-10 L 5.5,-10 L 4.5,2 Q 0,8 -4.5,2 Z" fill="#fbbf24" opacity="0.72"/>
      <line x1="0" y1="6" x2="0" y2="24" stroke="#fef08a" stroke-width="1.8"/>
      <line x1="-8" y1="24" x2="8" y2="24" stroke="#fef08a" stroke-width="2" stroke-linecap="round"/>
    </g>
    <!-- Right Flute tilted left -->
    <g transform="translate(11, 2) rotate(-13)">
      <path d="M -7,-22 L 7,-22 L 5,2 Q 0,9 -5,2 Z" fill="#38bdf8" fill-opacity="0.18" stroke="#fef08a" stroke-width="1.5"/>
      <path d="M -5.5,-10 L 5.5,-10 L 4.5,2 Q 0,8 -4.5,2 Z" fill="#f59e0b" opacity="0.78"/>
      <line x1="0" y1="6" x2="0" y2="24" stroke="#fef08a" stroke-width="1.8"/>
      <line x1="-8" y1="24" x2="8" y2="24" stroke="#fef08a" stroke-width="2" stroke-linecap="round"/>
    </g>
    <!-- Sparkle Clink Burst -->
    <path class="twinkle" d="M 0,-34 L 2,-26 L 9,-24 L 2,-22 L 0,-14 L -2,-22 L -9,-24 L -2,-26 Z" fill="#fef08a"/>
    <circle cx="-6" cy="-38" r="2" fill="#38bdf8" class="twinkle" style="--dl:-0.6s"/>
    <circle cx="8" cy="-36" r="2" fill="#f472b6" class="twinkle" style="--dl:-1.2s"/>
  </g>"""


def draw_party_balloons(x: int, y: int, scale: float = 1.0) -> str:
    return (
        f'<g transform="translate({x},{y}) scale({scale:.2f})">'
        f'<path d="M -9,16 Q -12,28 -6,36" stroke="#64748b" stroke-width="1" fill="none"/>'
        f'<path d="M 8,14 Q 11,26 5,36" stroke="#64748b" stroke-width="1" fill="none"/>'
        f'<ellipse cx="-9" cy="2" rx="10" ry="13" fill="#fbbf24" opacity="0.88"/>'
        f'<ellipse cx="-12" cy="-3" rx="2.5" ry="4" fill="#ffffff" opacity="0.45"/>'
        f'<ellipse cx="8" cy="0" rx="10" ry="13" fill="#f472b6" opacity="0.88"/>'
        f'<ellipse cx="5" cy="-5" rx="2.5" ry="4" fill="#ffffff" opacity="0.45"/>'
        f'<text x="-9" y="6" text-anchor="middle" fill="#0f172a" font-family="sans-serif" font-size="8" font-weight="800">27</text>'
        f'</g>'
    )


def draw_party_hat(cx: int, cy: int, scale: float = 1.0) -> str:
    """Festive gold & midnight-blue 2027 party cone hat tilted neatly on the ID avatar frame."""
    return (
        f'<g transform="translate({cx},{cy}) scale({scale:.2f}) rotate(14)">'
        f'<polygon points="0,-24 -18,6 18,6" fill="#1e293b" stroke="#fbbf24" stroke-width="1.8"/>'
        f'<line x1="-11" y1="-4" x2="11" y2="-4" stroke="#fbbf24" stroke-width="2.4"/>'
        f'<line x1="-6" y1="-13" x2="6" y2="-13" stroke="#38bdf8" stroke-width="2"/>'
        f'<circle cx="0" cy="-26" r="5" fill="#fbbf24"/>'
        f'<circle cx="-8" cy="2" r="2.2" fill="#f472b6"/>'
        f'<circle cx="8" cy="2" r="2.2" fill="#38bdf8"/>'
        f'</g>'
    )


def draw_badge_2027(cx: int, cy: int, scale: float = 1.0) -> str:
    return (
        f'<g transform="translate({cx},{cy}) scale({scale:.2f})">'
        f'<rect x="-26" y="-11" width="52" height="22" rx="11" fill="#131c2e" stroke="#fbbf24" stroke-width="1.4"/>'
        f'<text x="0" y="4" text-anchor="middle" fill="#fef08a" font-family="\'Fira Code\', monospace" font-size="11.5" font-weight="800">2027</text>'
        f'</g>'
    )


def build_countdown_2027() -> str:
    """Live animated countdown to 2027 New Year 12:00 AM IST (UTC+5:30) with pure-CSS ticking seconds & minutes."""
    w, h = 900, 175
    ist = dt.timezone(dt.timedelta(hours=5, minutes=30))
    now_ist = dt.datetime.now(ist)
    target_ist = dt.datetime(2027, 1, 1, 0, 0, 0, tzinfo=ist)
    rem_sec = int((target_ist - now_ist).total_seconds())
    celebrated = rem_sec <= 0

    if celebrated:
        days, hours, mins, secs = 0, 0, 0, 0
    else:
        days = rem_sec // 86400
        hours = (rem_sec % 86400) // 3600
        mins = (rem_sec % 3600) // 60
        secs = rem_sec % 60

    css = ny_shared_css(h) + """
    @keyframes tickTen {
      0%        { opacity: 1; }
      10%, 100% { opacity: 0; }
    }
    @keyframes tickSix {
      0%           { opacity: 1; }
      16.67%, 100% { opacity: 0; }
    }
    @keyframes miniSecRing {
      from { stroke-dashoffset: 0; }
      to   { stroke-dashoffset: -38; }
    }
    @keyframes colonBlink {
      0%, 49%  { opacity: 1; }
      50%, 100%{ opacity: 0.28; }
    }
    .sec-one  { animation: tickTen 10s step-end var(--dl, 0s) infinite; opacity: 0; }
    .sec-ten  { animation: tickSix 60s step-end var(--dl, 0s) infinite; opacity: 0; }
    .min-one  { animation: tickTen 600s step-end var(--dl, 0s) infinite; opacity: 0; }
    .min-ten  { animation: tickSix 3600s step-end var(--dl, 0s) infinite; opacity: 0; }
    .sec-ring { animation: miniSecRing 60s linear var(--dl, 0s) infinite; }
    .colon    { animation: colonBlink 1s step-end infinite; }"""

    def digit_stack(cx: int, cy: int, count: int, cls: str, delay_fn, col: str) -> str:
        items = []
        for d in range(count):
            dl = delay_fn(d)
            items.append(
                f'<text class="{cls}" style="--dl:{dl:.2f}s" x="{cx}" y="{cy}" '
                f'text-anchor="middle" fill="{col}" font-family="\'Fira Code\', monospace" '
                f'font-size="38" font-weight="800">{d}</text>'
            )
        return "".join(items)

    if celebrated:
        boxes_svg = (
            '<rect x="110" y="64" width="680" height="72" rx="14" fill="#131c2e" stroke="#fbbf24" stroke-width="1.5"/>'
            '<text x="450" y="106" text-anchor="middle" fill="#fef08a" font-family="\'Segoe UI\', sans-serif" font-size="26" font-weight="800">00 : 00 : 00 : 00 — HAPPY NEW YEAR 2027!</text>'
            '<text x="450" y="126" text-anchor="middle" fill="#4ade80" font-family="\'Fira Code\', monospace" font-size="11">NEW YEAR 2027 12:00 AM IST CELEBRATION IS LIVE</text>'
        )
        subtitle = "TARGET REACHED • JAN 01, 2027 • 12:00 AM IST"
    else:
        s_one = secs % 10
        s_ten = secs // 10
        m_one = mins % 10
        m_ten = mins // 10

        def sec_one_delay(d: int) -> float:
            t_show = (s_one - d) % 10
            return -float((10 - t_show) % 10)

        def sec_ten_delay(d: int) -> float:
            already = 9 - s_one
            steps_after = (s_ten - d) % 6
            t_start = steps_after * 10 - already
            return -float((-t_start) % 60)

        def min_one_delay(d: int) -> float:
            already = 59 - secs
            steps_after = (m_one - d) % 10
            t_start = steps_after * 60 - already
            return -float((-t_start) % 600)

        def min_ten_delay(d: int) -> float:
            already = (9 - m_one) * 60 + (59 - secs)
            steps_after = (m_ten - d) % 6
            t_start = steps_after * 600 - already
            return -float((-t_start) % 3600)

        # Card positions for DAYS : HOURS : MINUTES : SECONDS
        cards = [
            (114, "DAYS", f"{days:02d}", "#38bdf8", None),
            (296, "HOURS", f"{hours:02d}", "#a78bfa", None),
            (478, "MINUTES", None, "#fbbf24", "mins"),
            (660, "SECONDS", None, "#4ade80", "secs"),
        ]
        parts = []
        for idx, (bx, label, static_val, accent, mode) in enumerate(cards):
            parts.append(
                f'<rect x="{bx}" y="62" width="126" height="82" rx="13" fill="#0d1526" stroke="{accent}" stroke-opacity="0.55" stroke-width="1.4"/>'
                f'<line x1="{bx+12}" y1="100" x2="{bx+114}" y2="100" stroke="#1e293b" stroke-width="1"/>'
                f'<text x="{bx+63}" y="135" text-anchor="middle" fill="#94a3b8" font-family="\'Fira Code\', monospace" font-size="10.5" font-weight="700">{label}</text>'
            )
            if static_val is not None:
                parts.append(
                    f'<text x="{bx+49}" y="114" text-anchor="middle" fill="{accent}" font-family="\'Fira Code\', monospace" font-size="38" font-weight="800">{static_val[0]}</text>'
                    f'<text x="{bx+77}" y="114" text-anchor="middle" fill="{accent}" font-family="\'Fira Code\', monospace" font-size="38" font-weight="800">{static_val[1]}</text>'
                )
            elif mode == "mins":
                parts.append(digit_stack(bx + 49, 114, 6, "min-ten", min_ten_delay, accent))
                parts.append(digit_stack(bx + 77, 114, 10, "min-one", min_one_delay, accent))
            else:
                parts.append(digit_stack(bx + 49, 114, 6, "sec-ten", sec_ten_delay, accent))
                parts.append(digit_stack(bx + 77, 114, 10, "sec-one", sec_one_delay, accent))
                # Sweeping live seconds progress bar along bottom of SECONDS card
                ring_dl = -float(59 - secs)
                parts.append(
                    f'<circle cx="{bx+111}" cy="76" r="6" fill="none" stroke="#1e293b" stroke-width="2.5"/>'
                    f'<circle class="sec-ring" style="--dl:{ring_dl:.2f}s" cx="{bx+111}" cy="76" r="6" fill="none" stroke="#4ade80" stroke-width="2.5" '
                    f'stroke-dasharray="38" stroke-linecap="round" transform="rotate(-90 {bx+111} 76)"/>'
                )
            if idx < 3:
                cx_col = bx + 154
                parts.append(
                    f'<g class="colon">'
                    f'<circle cx="{cx_col}" cy="92" r="3.2" fill="#fbbf24"/>'
                    f'<circle cx="{cx_col}" cy="112" r="3.2" fill="#fbbf24"/>'
                    f'</g>'
                )
        boxes_svg = "".join(parts)
        subtitle = f"TARGET: JAN 01, 2027 • 12:00 AM IST • SYNCED {now_ist.strftime('%b %d, %H:%M IST')}"

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>{ny_shared_defs(w, h, "cdClip", 16)}</defs>
  <style>{css}</style>
  <g clip-path="url(#cdClip)">
    <rect width="{w}" height="{h}" fill="url(#nyBg)"/>
    {draw_firework(54, 98, "#fbbf24", "#38bdf8", 0.85, -0.5, 3.6)}
    {draw_firework(846, 98, "#f472b6", "#fbbf24", 0.85, -1.7, 3.8)}

    <circle cx="274" cy="40" r="4" fill="#4ade80"/>
    <text x="456" y="44" text-anchor="middle" fill="#fef08a" font-family="'Fira Code', monospace" font-size="12.5" font-weight="700">2027 NEW YEAR COUNTDOWN • LIVE 12:00 AM IST</text>
    {boxes_svg}
    <text x="450" y="155" text-anchor="middle" fill="#94a3b8" font-family="'Fira Code', monospace" font-size="10">{esc(subtitle)}</text>

    {celebration_particles_layer(w, h, seed=20270, count=24)}
    {newyear_frame_layer(w, h, scale=0.95, show_lights=True, top_thick=9, bot_thick=9)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#nyGoldBorder)" stroke-width="1.5"/>
</svg>"""


def build_hero_banner(data: dict[str, Any]) -> str:
    w, h = 900, 270
    css = ny_shared_css(h) + """
    @keyframes auroraShift {
      0%, 100% { transform: translateX(0px) scaleY(1); opacity: 0.72; }
      50%      { transform: translateX(-28px) scaleY(1.08); opacity: 0.96; }
    }
    @keyframes floatSoft {
      0%, 100% { transform: translateY(0px); }
      50%      { transform: translateY(-4px); }
    }
    @keyframes starSpin {
      from { transform: rotate(0deg); }
      to   { transform: rotate(360deg); }
    }
    @keyframes caretBlink {
      0%, 49%  { opacity: 1; }
      50%, 100% { opacity: 0; }
    }
    .aurora-1 { animation: auroraShift 9s ease-in-out infinite; }
    .aurora-2 { animation: auroraShift 12s ease-in-out -4s infinite reverse; }
    .anim-float { animation: floatSoft 3.8s ease-in-out infinite; }
    .star-spin { animation: starSpin 14s linear infinite; transform-origin: 0px 0px; }
    .caret { animation: caretBlink 1.1s steps(1) infinite; }"""

    stars = []
    rng = random.Random(2027)
    for _ in range(32):
        sx = rng.randint(25, w - 25)
        sy = rng.randint(26, h - 55)
        sr = rng.uniform(0.9, 1.8)
        dl = -rng.uniform(0.0, 2.8)
        stars.append(
            f'<circle cx="{sx}" cy="{sy}" r="{sr:.1f}" fill="#fef08a" class="twinkle" style="--dl:{dl:.2f}s"/>'
        )

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    {ny_shared_defs(w, h, "heroClip", 18)}
    <linearGradient id="auroraA" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.12"/>
      <stop offset="35%" stop-color="#38bdf8" stop-opacity="0.32"/>
      <stop offset="70%" stop-color="#a78bfa" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#f472b6" stop-opacity="0.2"/>
    </linearGradient>
    <linearGradient id="auroraB" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#4ade80" stop-opacity="0"/>
      <stop offset="48%" stop-color="#fbbf24" stop-opacity="0.22"/>
      <stop offset="85%" stop-color="#38bdf8" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#fbbf24" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="heroTitleGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="50%" stop-color="#fef08a"/>
      <stop offset="100%" stop-color="#7dd3fc"/>
    </linearGradient>
  </defs>
  <style>{css}</style>

  <g clip-path="url(#heroClip)">
    <rect width="{w}" height="{h}" fill="url(#nyBg)"/>
    <path class="aurora-1" d="M -40,82 Q 180,25 390,82 T 780,55 T 960,75 L 960,0 L -40,0 Z" fill="url(#auroraA)"/>
    <path class="aurora-2" d="M -20,108 Q 240,52 480,102 T 940,68 L 940,0 L -20,0 Z" fill="url(#auroraB)"/>
    {''.join(stars)}

    <!-- Fireworks in the Midnight Sky -->
    {draw_firework(198, 76, "#fbbf24", "#f472b6", 1.12, -0.4, 3.6)}
    {draw_firework(702, 74, "#38bdf8", "#fef08a", 1.08, -1.8, 3.8)}
    {draw_firework(96, 62, "#f472b6", "#38bdf8", 0.78, -2.5, 4.1)}
    {draw_firework(818, 64, "#4ade80", "#fbbf24", 0.78, -1.1, 3.9)}

    <path d="M 0,228 Q 190,204 410,226 T 900,214 L 900,270 L 0,270 Z" fill="#0f172a" opacity="0.88"/>
    <path d="M 0,244 Q 270,224 540,246 T 900,236 L 900,270 L 0,270 Z" fill="#172038" opacity="0.94"/>

    <!-- Left Corner: Midnight 12:00 Countdown Clock + 2027 Emblem -->
    {draw_midnight_clock(102, 162, scale=1.0)}

    <!-- Right Corner: Clinking Champagne Flutes + 2027 Celebration Badge -->
    <g class="anim-float">
      {draw_champagne_toast(796, 152, scale=1.12)}
      {draw_badge_2027(796, 206, scale=1.08)}
    </g>

    <!-- Center: Recruiter-Ready Hero Badge -->
    <g class="anim-float">
      <rect x="200" y="44" width="500" height="28" rx="14" fill="#131c2e" stroke="#fbbf24" stroke-opacity="0.72" stroke-width="1.2"/>
      <circle cx="220" cy="58" r="4" fill="#4ade80"/>
      <text x="458" y="62" text-anchor="middle" fill="#fef08a" font-family="'Fira Code', monospace" font-size="10.8" font-weight="700">NEURAL PROMPT &amp; WEB ARCHITECT • AVAILABLE FOR HIRE</text>
    </g>

    <!-- Main Greeting + Rotating New Year Starburst -->
    <text x="434" y="130" text-anchor="middle" fill="url(#heroTitleGrad)" font-family="'Segoe UI', -apple-system, sans-serif" font-size="40" font-weight="800" letter-spacing="-0.5">Hi there, I'm Ajeesh</text>
    <g transform="translate(650, 115)">
      <g class="star-spin">
        <circle cx="0" cy="0" r="15.5" fill="#1e293b" stroke="#fbbf24" stroke-width="1.6"/>
        <path d="M 0,-10 L 2.5,-2.5 L 10,0 L 2.5,2.5 L 0,10 L -2.5,2.5 L -10,0 L -2.5,-2.5 Z" fill="#fef08a"/>
        <circle cx="0" cy="0" r="2.4" fill="#38bdf8"/>
      </g>
    </g>

    <!-- Subtitle + Blinking Caret -->
    <text x="442" y="166" text-anchor="middle" fill="#cbd5e1" font-family="'Segoe UI', -apple-system, sans-serif" font-size="14.4" font-weight="500">AI Prompt Engineer • LLM Integration • Interactive Web Apps</text>
    <rect x="658" y="152" width="8" height="15" rx="2" fill="#fbbf24" class="caret"/>

    <!-- Telemetry Strip -->
    <rect x="166" y="190" width="568" height="33" rx="10" fill="#0f172a" fill-opacity="0.92" stroke="#334155" stroke-width="1"/>
    <text x="242" y="211" text-anchor="middle" fill="#7dd3fc" font-family="'Fira Code', monospace" font-size="11.2">{data['repos']} Public Repos</text>
    <circle cx="316" cy="207" r="2" fill="#fbbf24"/>
    <text x="394" y="211" text-anchor="middle" fill="#fef08a" font-family="'Fira Code', monospace" font-size="11.2">{data['contribs']} Contributions</text>
    <circle cx="472" cy="207" r="2" fill="#4ade80"/>
    <text x="536" y="211" text-anchor="middle" fill="#4ade80" font-family="'Fira Code', monospace" font-size="11.2">7 Live Apps</text>
    <circle cx="600" cy="207" r="2" fill="#f472b6"/>
    <text x="664" y="211" text-anchor="middle" fill="#cbd5e1" font-family="'Fira Code', monospace" font-size="11.2">Nagercoil, TN</text>

    {celebration_particles_layer(w, h, seed=20271, count=36)}
    {newyear_frame_layer(w, h, scale=1.08, show_lights=True, top_thick=11, bot_thick=11)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="18" stroke="url(#nyGoldBorder)" stroke-width="1.5"/>
</svg>"""


def build_snow_divider(seed: int = 77) -> str:
    w, h = 900, 44
    css = ny_shared_css(h) + """
    @keyframes beamSlide {
      0%   { transform: translateX(-260px); }
      100% { transform: translateX(960px); }
    }
    .beam { animation: beamSlide 5.2s linear infinite; }"""
    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    {ny_shared_defs(w, h, "divClip", 12)}
    <linearGradient id="divLine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.35"/>
      <stop offset="50%" stop-color="#38bdf8" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="#f472b6" stop-opacity="0.35"/>
    </linearGradient>
    <linearGradient id="divBeam" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#fef08a" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>{css}</style>
  <g clip-path="url(#divClip)">
    <rect width="{w}" height="{h}" fill="#070c1a" rx="12"/>
    <rect x="50" y="21" width="800" height="2" rx="1" fill="url(#divLine)"/>
    <rect class="beam" x="0" y="20" width="180" height="4" rx="2" fill="url(#divBeam)"/>
    <circle cx="190" cy="22" r="3.5" fill="#fbbf24" class="bulb-a"/>
    <circle cx="320" cy="22" r="3.5" fill="#38bdf8" class="bulb-b"/>
    {draw_badge_2027(450, 22, scale=0.82)}
    <circle cx="580" cy="22" r="3.5" fill="#f472b6" class="bulb-a"/>
    <circle cx="710" cy="22" r="3.5" fill="#4ade80" class="bulb-b"/>
    {celebration_particles_layer(w, h, seed=seed, count=14)}
    {newyear_frame_layer(w, h, scale=0.52, show_lights=False, top_thick=7, bot_thick=7)}
  </g>
</svg>"""


def build_card_interfaces() -> str:
    w, h = 438, 255
    css = ny_shared_css(h) + """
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
    {ny_shared_defs(w, h, "ifaceClip", 16)}
    <linearGradient id="uiBarGrad" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#fbbf24"/>
    </linearGradient>
    <linearGradient id="sheenUi" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#fef08a" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>{css}</style>
  <g clip-path="url(#ifaceClip)">
    <rect width="{w}" height="{h}" fill="url(#nyBg)"/>
    {draw_firework(54, 48, "#fbbf24", "#38bdf8", 0.72, -0.5, 3.6)}
    <text x="219" y="46" text-anchor="middle" fill="#fef08a" font-family="'Segoe UI', sans-serif" font-size="15.5" font-weight="700">AI Prompt &amp; LLM Architecture</text>

    <rect x="44" y="60" width="350" height="124" rx="12" fill="#111a2e" stroke="#253554" stroke-width="1.2"/>
    <circle cx="62" cy="74" r="4" fill="#fbbf24"/>
    <circle cx="75" cy="74" r="4" fill="#f472b6"/>
    <circle cx="88" cy="74" r="4" fill="#4ade80"/>
    <rect x="110" y="69" width="160" height="10" rx="5" fill="#1e293b"/>
    <rect x="322" y="68" width="58" height="12" rx="6" fill="#fbbf24" fill-opacity="0.18" stroke="#fbbf24" stroke-opacity="0.55"/>
    <text x="351" y="77" text-anchor="middle" fill="#fef08a" font-family="monospace" font-size="8">LLM CORE</text>

    <rect x="58" y="90" width="150" height="82" rx="8" fill="#090f1d" stroke="#1e293b"/>
    <rect x="70" y="102" width="70" height="6" rx="3" fill="#fbbf24" opacity="0.88"/>
    <rect x="70" y="115" width="112" height="6" rx="3" fill="#38bdf8" opacity="0.72"/>
    <rect x="82" y="128" width="90" height="6" rx="3" fill="#4ade80" opacity="0.72"/>
    <rect x="82" y="141" width="64" height="6" rx="3" fill="#f472b6" opacity="0.78"/>
    <rect x="70" y="154" width="102" height="6" rx="3" fill="#64748b" opacity="0.55"/>

    <rect x="220" y="90" width="160" height="82" rx="8" fill="#090f1d" stroke="#1e293b"/>
    <g transform="translate(238, 160)"><rect class="bar-a" x="0" y="-42" width="14" height="42" rx="4" fill="url(#uiBarGrad)"/></g>
    <g transform="translate(260, 160)"><rect class="bar-b" x="0" y="-54" width="14" height="54" rx="4" fill="url(#uiBarGrad)"/></g>
    <g transform="translate(282, 160)"><rect class="bar-a" style="animation-delay:-0.8s" x="0" y="-36" width="14" height="36" rx="4" fill="url(#uiBarGrad)"/></g>
    <g transform="translate(304, 160)"><rect class="bar-b" style="animation-delay:-1.2s" x="0" y="-50" width="14" height="50" rx="4" fill="url(#uiBarGrad)"/></g>
    <g transform="translate(326, 160)"><rect class="bar-a" style="animation-delay:-1.6s" x="0" y="-44" width="14" height="44" rx="4" fill="url(#uiBarGrad)"/></g>
    <g transform="translate(348, 160)"><rect class="bar-b" style="animation-delay:-0.5s" x="0" y="-30" width="14" height="30" rx="4" fill="url(#uiBarGrad)"/></g>

    <rect class="ui-scan" x="0" y="60" width="90" height="124" fill="url(#sheenUi)"/>
    <g transform="translate(270, 136)">
      <g class="cursor-ptr">
        <path d="M0,0 L0,16 L4,12 L8,19 L11,17 L7,10 L13,10 Z" fill="#ffffff" stroke="#0f172a" stroke-width="1"/>
      </g>
    </g>

    <text x="219" y="206" text-anchor="middle" fill="#cbd5e1" font-family="'Segoe UI', sans-serif" font-size="11.2">System Prompts, CoT, ReAct &amp; Evaluation</text>
    <text x="219" y="222" text-anchor="middle" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11.2">Claude 3.7, Gemini Vertex AI &amp; OpenAI ↗</text>

    {draw_champagne_toast(394, 214, 0.72)}
    {draw_party_balloons(38, 212, 0.78)}

    {celebration_particles_layer(w, h, seed=20272, count=22)}
    {newyear_frame_layer(w, h, scale=0.88, show_lights=True, top_thick=10, bot_thick=10)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#nyGoldBorder)" stroke-width="1.5"/>
</svg>"""


def build_card_mindset() -> str:
    w, h = 438, 255
    css = ny_shared_css(h) + """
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
    {ny_shared_defs(w, h, "mindClip", 16)}
    <radialGradient id="mindGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.42"/>
      <stop offset="65%" stop-color="#38bdf8" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#0a1220" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>{css}</style>
  <g clip-path="url(#mindClip)">
    <rect width="{w}" height="{h}" fill="url(#nyBg)"/>
    {draw_firework(386, 48, "#f472b6", "#fbbf24", 0.72, -1.2, 3.8)}
    <text x="219" y="46" text-anchor="middle" fill="#7dd3fc" font-family="'Segoe UI', sans-serif" font-size="15.5" font-weight="700">Next-Gen Web &amp; Interactive UX</text>

    <rect x="44" y="60" width="350" height="124" rx="12" fill="#111a2e" stroke="#253554" stroke-width="1.2"/>
    <circle cx="219" cy="122" r="64" fill="url(#mindGlow)"/>

    <path id="sigPath1" d="M 88,100 Q 154,76 219,122 T 350,100" stroke="#38bdf8" stroke-opacity="0.45" stroke-width="1.6" fill="none"/>
    <path id="sigPath2" d="M 88,144 Q 154,168 219,122 T 350,144" stroke="#fbbf24" stroke-opacity="0.45" stroke-width="1.6" fill="none"/>
    <circle cx="219" cy="122" r="38" stroke="#fbbf24" stroke-opacity="0.42" stroke-dasharray="6 6" stroke-width="1.4" class="ring-dash"/>

    <circle r="4" fill="#7dd3fc">
      <animateMotion dur="3.1s" repeatCount="indefinite"><mpath href="#sigPath1"/></animateMotion>
    </circle>
    <circle r="4" fill="#fbbf24">
      <animateMotion dur="3.7s" begin="-1.4s" repeatCount="indefinite"><mpath href="#sigPath2"/></animateMotion>
    </circle>

    <g>
      <circle cx="88" cy="100" r="14" fill="#0f172a" stroke="#38bdf8" stroke-width="1.5"/>
      <text x="88" y="104" text-anchor="middle" fill="#bae6fd" font-family="monospace" font-size="8.5" font-weight="700">CSS</text>
      <circle cx="88" cy="144" r="14" fill="#0f172a" stroke="#a78bfa" stroke-width="1.5"/>
      <text x="88" y="148" text-anchor="middle" fill="#ddd6fe" font-family="monospace" font-size="8.5" font-weight="700">UX</text>
      <circle cx="350" cy="100" r="14" fill="#0f172a" stroke="#4ade80" stroke-width="1.5"/>
      <text x="350" y="104" text-anchor="middle" fill="#bbf7d0" font-family="monospace" font-size="8.5" font-weight="700">JS</text>
      <circle cx="350" cy="144" r="14" fill="#0f172a" stroke="#fbbf24" stroke-width="1.5"/>
      <text x="350" y="148" text-anchor="middle" fill="#fef08a" font-family="monospace" font-size="8.5" font-weight="700">APP</text>
    </g>

    <g class="core-orb">
      <circle cx="219" cy="122" r="22" fill="#172554" stroke="#fbbf24" stroke-width="2"/>
      <text x="219" y="126" text-anchor="middle" fill="#fef08a" font-family="monospace" font-size="11" font-weight="800">2027</text>
    </g>

    <text x="219" y="206" text-anchor="middle" fill="#cbd5e1" font-family="'Segoe UI', sans-serif" font-size="11.2">HTML5, CSS3 Masks, React, TS &amp; Web Audio API</text>
    <text x="219" y="222" text-anchor="middle" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11.2">Spotlight Reveals, Canvas 2D &amp; Glassmorphism ↗</text>

    {draw_badge_2027(48, 224, 0.72)}
    {draw_firework(396, 214, "#fbbf24", "#4ade80", 0.7, -0.8, 3.5)}

    {celebration_particles_layer(w, h, seed=20273, count=22)}
    {newyear_frame_layer(w, h, scale=0.88, show_lights=True, top_thick=10, bot_thick=10)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#nyGoldBorder)" stroke-width="1.5"/>
</svg>"""


def build_tech_orbit() -> str:
    w, h = 900, 290
    css = ny_shared_css(h) + """
    @keyframes spinCw  { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    @keyframes corePulse {
      0%, 100% { transform: scale(1); }
      50%      { transform: scale(1.09); }
    }
    @keyframes pillPulse {
      0%, 100% { stroke-opacity: 0.42; }
      50%      { stroke-opacity: 0.98; }
    }
    .orbit-cw  { animation: spinCw 18s linear infinite; transform-origin: 0px 0px; }
    .core-p    { animation: corePulse 2.8s ease-in-out infinite; transform-origin: 0px 0px; }
    .pill-anim { animation: pillPulse 3.6s ease-in-out var(--dl, 0s) infinite; }"""

    icon_bolt = '<path d="M 6,0 L 1,8 L 5,8 L 4,14 L 10,6 L 6,6 Z" fill="#fbbf24"/>'
    icon_chip = '<rect x="1" y="2" width="10" height="10" rx="2" stroke="#38bdf8" stroke-width="1.4" fill="none"/><circle cx="6" cy="7" r="2" fill="#38bdf8"/>'
    icon_cloud = '<path d="M 3,11 H 10 A 2.5,2.5 0 0,0 10,6 A 3.5,3.5 0 0,0 3.3,5.5 A 2.5,2.5 0 0,0 3,11 Z" fill="#4ade80"/>'

    groups = [
        (icon_bolt, "AI PROMPT & LLM SYSTEMS", 58, "#fef08a", [
            ("System Prompts", "#fbbf24"), ("CoT & ReAct", "#38bdf8"), ("Claude / OpenAI", "#f472b6"), ("Gemini / Vertex", "#a78bfa"),
        ]),
        (icon_chip, "NEXT-GEN WEB & UX MOTION", 132, "#7dd3fc", [
            ("React & Vite", "#38bdf8"), ("TypeScript", "#60a5fa"), ("Tailwind CSS", "#2dd4bf"), ("HTML5 / CSS3", "#fbbf24"),
        ]),
        (icon_cloud, "DATA, MOBILE & SHIPPING", 206, "#5eead4", [
            ("MongoDB", "#4ade80"), ("Kotlin Android", "#a78bfa"), ("Python / Node", "#4ade80"), ("Canvas / Audio", "#fb7185"),
        ]),
    ]

    pills_svg: list[str] = []
    idx = 0
    for icon, title, y, tcolor, items in groups:
        pills_svg.append(
            f'<g transform="translate(376, {y-11})">{icon}</g>'
            f'<text x="394" y="{y}" fill="{tcolor}" font-family="\'Segoe UI\', sans-serif" font-size="12.2" font-weight="700" letter-spacing="0.4">{esc(title)}</text>'
        )
        x = 376
        for label, accent in items:
            pw = max(78, int(len(label) * 6.4 + 22))
            dl = -0.35 * idx
            pills_svg.append(
                f'<rect class="pill-anim" style="--dl:{dl:.2f}s" x="{x}" y="{y+10}" width="{pw}" height="28" rx="8" '
                f'fill="#131c2e" stroke="{accent}" stroke-width="1.2"/>'
                f'<circle cx="{x+12}" cy="{y+24}" r="3" fill="{accent}"/>'
                f'<text x="{x+20}" y="{y+28}" fill="#f1f5f9" font-family="\'Segoe UI\', sans-serif" font-size="10.8" font-weight="600">{esc(label)}</text>'
            )
            x += pw + 7
            idx += 1

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    {ny_shared_defs(w, h, "orbitClip", 16)}
    <radialGradient id="orbitGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.3"/>
      <stop offset="55%" stop-color="#38bdf8" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#090f1d" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ringGradA" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fbbf24"/>
      <stop offset="50%" stop-color="#fef08a"/>
      <stop offset="100%" stop-color="#f472b6"/>
    </linearGradient>
    <linearGradient id="ringGradB" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="50%" stop-color="#a78bfa"/>
      <stop offset="100%" stop-color="#4ade80"/>
    </linearGradient>
  </defs>
  <style>{css}</style>

  <g clip-path="url(#orbitClip)">
    <rect width="{w}" height="{h}" fill="url(#arcticBg)" opacity="0"/>
    <rect width="{w}" height="{h}" fill="url(#nyBg)"/>

    <g transform="translate(192, 148)">
      <circle cx="0" cy="0" r="108" fill="url(#orbitGlow)"/>
      <g class="orbit-cw">
        <circle cx="0" cy="0" r="92" stroke="#fbbf24" stroke-opacity="0.28" stroke-width="1.2" stroke-dasharray="4 7"/>
      </g>

      <g transform="rotate(-24)">
        <path id="orbTrack1" d="M -98,0 A 98,33 0 1,0 98,0 A 98,33 0 1,0 -98,0 Z" stroke="url(#ringGradA)" stroke-width="2" fill="none" opacity="0.92"/>
        <circle r="5" fill="#fbbf24">
          <animateMotion dur="5.5s" repeatCount="indefinite"><mpath href="#orbTrack1"/></animateMotion>
        </circle>
        <circle r="4.5" fill="#f472b6">
          <animateMotion dur="5.5s" begin="-2.75s" repeatCount="indefinite"><mpath href="#orbTrack1"/></animateMotion>
        </circle>
      </g>

      <g transform="rotate(32)">
        <path id="orbTrack2" d="M -98,0 A 98,33 0 1,0 98,0 A 98,33 0 1,0 -98,0 Z" stroke="url(#ringGradB)" stroke-width="1.8" fill="none" opacity="0.85"/>
        <circle r="4.8" fill="#4ade80">
          <animateMotion dur="7s" repeatCount="indefinite"><mpath href="#orbTrack2"/></animateMotion>
        </circle>
        <circle r="4.2" fill="#38bdf8">
          <animateMotion dur="7s" begin="-3.5s" repeatCount="indefinite"><mpath href="#orbTrack2"/></animateMotion>
        </circle>
      </g>

      <g transform="rotate(86)">
        <ellipse cx="0" cy="0" rx="82" ry="24" stroke="#fef08a" stroke-opacity="0.32" stroke-width="1.2" stroke-dasharray="3 5"/>
      </g>

      <g class="core-p">
        <circle cx="0" cy="0" r="30" fill="#0f172a" stroke="#fbbf24" stroke-width="2.2"/>
        <circle cx="0" cy="0" r="24" fill="#172554" stroke="#38bdf8" stroke-opacity="0.65" stroke-width="1.2"/>
        <text x="0" y="6" text-anchor="middle" fill="#fef08a" font-family="'Fira Code', monospace" font-size="16" font-weight="700">&lt;/&gt;</text>
      </g>
    </g>

    <line x1="362" y1="46" x2="362" y2="246" stroke="#1e293b" stroke-width="1.5"/>

    {''.join(pills_svg)}

    <!-- 2027 New Year Elements -->
    {draw_firework(62, 68, "#fbbf24", "#38bdf8", 0.85, -0.7, 3.6)}
    {draw_firework(848, 224, "#f472b6", "#fbbf24", 0.82, -1.9, 3.9)}
    {draw_party_balloons(52, 232, 0.82)}
    {draw_badge_2027(316, 250, 0.78)}

    {celebration_particles_layer(w, h, seed=20274, count=28)}
    {newyear_frame_layer(w, h, scale=1.02, show_lights=True, top_thick=10, bot_thick=10)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#nyGoldBorder)" stroke-width="1.5"/>
</svg>"""


def build_id_card(data: dict[str, Any], avatar_uri: str) -> str:
    w, h = 900, 330
    css = ny_shared_css(h) + """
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
             '<text x="155" y="134" text-anchor="middle" fill="#fef08a" font-size="26" font-weight="700">A</text>'
    )

    skills = [
        ("AI Prompt Eng. (System / CoT / ReAct / Eval)", 96, 480, "#fbbf24", "#fef08a", 194),
        ("LLM Orchestration (Claude / Gemini / OpenAI / Tools)", 94, 470, "#f472b6", "#fbbf24", 226),
        ("Next-Gen Web & UX Motion (HTML5 / CSS3 / React / TS)", 92, 460, "#38bdf8", "#a78bfa", 258),
        ("MongoDB, SheetJS, Kotlin Android & Automation", 86, 430, "#4ade80", "#38bdf8", 290),
    ]
    skill_bars = []
    for label, pct, fill_w, c1, c2, sy in skills:
        gid = f"sk_{sy}"
        cid = f"skc_{sy}"
        skill_bars.append(
            f'<defs>'
            f'<linearGradient id="{gid}" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="{c1}"/><stop offset="100%" stop-color="{c2}"/></linearGradient>'
            f'<clipPath id="{cid}"><rect x="325" y="{sy}" width="{fill_w}" height="7" rx="3.5"/></clipPath>'
            f'</defs>'
            f'<text x="325" y="{sy-6}" fill="#cbd5e1" font-family="\'Fira Code\', monospace" font-size="10.8">{esc(label)}</text>'
            f'<text x="825" y="{sy-6}" text-anchor="end" fill="{c1}" font-family="\'Fira Code\', monospace" font-size="10.8" font-weight="700">{pct}%</text>'
            f'<rect x="325" y="{sy}" width="500" height="7" rx="3.5" fill="#1e293b"/>'
            f'<rect x="325" y="{sy}" width="{fill_w}" height="7" rx="3.5" fill="url(#{gid})"/>'
            f'<g clip-path="url(#{cid})"><rect class="bar-shimmer" x="325" y="{sy}" width="90" height="7" fill="#ffffff" opacity="0.35"/></g>'
        )

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
  <defs>
    {ny_shared_defs(w, h, "idCardClip", 16)}
    <clipPath id="avatarClip">
      <circle cx="155" cy="126" r="50"/>
    </clipPath>
    <clipPath id="innerBadgeClip">
      <rect x="46" y="42" width="218" height="252" rx="14"/>
    </clipPath>
    <linearGradient id="avatarRingGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fbbf24"/>
      <stop offset="50%" stop-color="#fef08a"/>
      <stop offset="100%" stop-color="#38bdf8"/>
    </linearGradient>
    <linearGradient id="holoSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#fef08a" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>{css}</style>

  <g clip-path="url(#idCardClip)">
    <rect width="{w}" height="{h}" fill="url(#nyBg)"/>

    <g class="badge-swing">
      <line x1="155" y1="0" x2="155" y2="34" stroke="#fbbf24" stroke-width="5"/>
      <circle cx="155" cy="36" r="8" fill="#0f172a" stroke="#fef08a" stroke-width="2.5"/>
      <rect x="46" y="42" width="218" height="252" rx="14" fill="#111a2e" stroke="#fbbf24" stroke-opacity="0.58" stroke-dasharray="5 3" stroke-width="1.3"/>

      <g clip-path="url(#innerBadgeClip)">
        <circle cx="155" cy="126" r="62" fill="#fbbf24" fill-opacity="0.12"/>
        <g clip-path="url(#avatarClip)">
          {avatar_markup}
        </g>
        <g transform="translate(155, 126)">
          <circle class="ring-spin" cx="0" cy="0" r="52" stroke="url(#avatarRingGrad)" stroke-width="3" stroke-dasharray="55 18 28 16"/>
        </g>
        <circle cx="155" cy="126" r="50" stroke="#fef08a" stroke-opacity="0.45" stroke-width="1"/>

        <text x="155" y="200" text-anchor="middle" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="18" font-weight="800">Ajeesh I V</text>
        <circle cx="77" cy="218" r="3.8" fill="#4ade80" class="dot-live"/>
        <text x="161" y="222" text-anchor="middle" fill="#4ade80" font-family="'Fira Code', monospace" font-size="10.5" font-weight="600">AVAILABLE FOR HIRE</text>
        <text x="155" y="242" text-anchor="middle" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11.2">AI Prompt &amp; Web Architect</text>
        <rect x="64" y="256" width="182" height="22" rx="11" fill="#0f172a" stroke="#fbbf24" stroke-opacity="0.55"/>
        <text x="155" y="271" text-anchor="middle" fill="#fef08a" font-family="'Fira Code', monospace" font-size="9.5">S.T. HINDU COLLEGE • IST</text>

        <path d="M 46,60 C 56,50 72,46 96,42 L 46,42 Z" fill="#fbbf24" opacity="0.28"/>
        <path d="M 264,60 C 254,50 238,46 214,42 L 264,42 Z" fill="#fbbf24" opacity="0.28"/>
        <rect class="sheen" x="46" y="42" width="85" height="260" fill="url(#holoSheen)"/>
      </g>

      {draw_party_hat(184, 70, scale=0.72)}
    </g>

    <text x="325" y="60" fill="#fbbf24" font-family="'Fira Code', monospace" font-size="12" font-weight="600">// CANDIDATE DOSSIER • NAGERCOIL, TN, INDIA</text>
    <text x="325" y="84" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="21" font-weight="800">AI Prompt Engineer &amp; Web Architect</text>

    <rect x="325" y="102" width="156" height="60" rx="12" fill="#131c2e" stroke="#253554" stroke-width="1.2"/>
    <text x="342" y="129" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="16.5" font-weight="800">@{esc(data['login'])}</text>
    <text x="342" y="149" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11">1K+ LinkedIn • IST</text>

    <rect x="497" y="102" width="156" height="60" rx="12" fill="#131c2e" stroke="#253554" stroke-width="1.2"/>
    <text x="514" y="129" fill="#4ade80" font-family="'Segoe UI', sans-serif" font-size="16" font-weight="800">{data['repos']} Repos • {data['stars']}★</text>
    <text x="514" y="149" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11">7 Live • 7 Certs</text>

    <rect x="669" y="102" width="156" height="60" rx="12" fill="#131c2e" stroke="#253554" stroke-width="1.2"/>
    <text x="686" y="129" fill="#fbbf24" font-family="'Segoe UI', sans-serif" font-size="16" font-weight="800">{data['contribs']} Contribs</text>
    <text x="686" y="149" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="11">Last 12 Months</text>

    {''.join(skill_bars)}

    <!-- 2027 New Year Elements -->
    {draw_firework(854, 68, "#fbbf24", "#f472b6", 0.85, -0.6, 3.6)}
    {draw_champagne_toast(854, 272, 0.78)}
    {draw_party_balloons(288, 272, 0.72)}

    {celebration_particles_layer(w, h, seed=20275, count=30)}
    {newyear_frame_layer(w, h, scale=1.02, show_lights=True, top_thick=10, bot_thick=10)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#nyGoldBorder)" stroke-width="1.5"/>
</svg>"""


def build_project_card(
    seed: int,
    clip_id: str,
    title: str,
    subtitle: str,
    stack: str,
    accent: str,
    icon_svg: str,
    ny_svg: str,
    extra_css: str,
) -> str:
    w, h = 438, 210
    css = ny_shared_css(h) + extra_css
    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    {ny_shared_defs(w, h, clip_id, 16)}
  </defs>
  <style>{css}</style>
  <g clip-path="url(#{clip_id})">
    <rect width="{w}" height="{h}" fill="url(#nyBg)"/>
    <rect x="30" y="54" width="98" height="98" rx="12" fill="#111a2e" stroke="{accent}" stroke-opacity="0.48" stroke-width="1.2"/>
    {icon_svg}

    <circle cx="152" cy="66" r="4" fill="#fbbf24"/>
    <text x="164" y="70" fill="{accent}" font-family="'Fira Code', monospace" font-size="10.2" font-weight="600">2027 BUILD • CLICK TO OPEN ↗</text>
    <text x="148" y="96" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="16" font-weight="800">{esc(title)}</text>
    <text x="148" y="118" fill="#cbd5e1" font-family="'Segoe UI', sans-serif" font-size="11.5">{esc(subtitle)}</text>

    <rect x="148" y="134" width="248" height="24" rx="7" fill="#131c2e" stroke="#253554"/>
    <text x="160" y="150" fill="#94a3b8" font-family="'Fira Code', monospace" font-size="10.5">{esc(stack)}</text>

    {ny_svg}
    {celebration_particles_layer(w, h, seed=seed, count=20)}
    {newyear_frame_layer(w, h, scale=0.82, show_lights=True, top_thick=10, bot_thick=10)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#nyGoldBorder)" stroke-width="1.5"/>
</svg>"""


def build_mini_project_card(
    seed: int,
    clip_id: str,
    tag: str,
    title: str,
    line1: str,
    line2: str,
    stack: str,
    accent: str,
    icon_svg: str,
) -> str:
    """Compact 3-per-row clickable visual card for live deployments and GitHub suites."""
    w, h = 288, 168
    css = ny_shared_css(h)
    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>{ny_shared_defs(w, h, clip_id, 14)}</defs>
  <style>{css}</style>
  <g clip-path="url(#{clip_id})">
    <rect width="{w}" height="{h}" fill="url(#nyBg)"/>
    <circle cx="28" cy="40" r="3.2" fill="{accent}"/>
    <text x="38" y="43.5" fill="{accent}" font-family="'Fira Code', monospace" font-size="8.6" font-weight="700">{esc(tag)}</text>

    <rect x="22" y="54" width="46" height="46" rx="10" fill="#111a2e" stroke="{accent}" stroke-opacity="0.55" stroke-width="1.2"/>
    {icon_svg}

    <text x="78" y="71" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="14" font-weight="800">{esc(title)}</text>
    <text x="78" y="87" fill="#cbd5e1" font-family="'Segoe UI', sans-serif" font-size="9.6">{esc(line1)}</text>
    <text x="78" y="100" fill="#94a3b8" font-family="'Segoe UI', sans-serif" font-size="9.6">{esc(line2)}</text>

    <rect x="22" y="114" width="244" height="22" rx="6" fill="#131c2e" stroke="#253554"/>
    <text x="144" y="128.5" text-anchor="middle" fill="#cbd5e1" font-family="'Fira Code', monospace" font-size="9.2">{esc(stack)}</text>

    {draw_firework(264, 42, accent, "#fbbf24", 0.52, -0.7, 3.6)}
    {celebration_particles_layer(w, h, seed=seed, count=14)}
    {newyear_frame_layer(w, h, scale=0.68, show_lights=True, top_thick=8, bot_thick=8)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="14" stroke="url(#nyGoldBorder)" stroke-width="1.4"/>
</svg>"""


def build_capabilities_pipeline() -> str:
    """Visual 4-stage AI Prompt -> LLM -> Interactive Web -> Production flow diagram."""
    w, h = 900, 225
    css = ny_shared_css(h) + """
    @keyframes nodePulse {
      0%, 100% { stroke-opacity: 0.48; }
      50%      { stroke-opacity: 0.96; }
    }
    .cap-card { animation: nodePulse 3.4s ease-in-out var(--dl, 0s) infinite; }"""

    stages = [
        (36, "#fbbf24", "01 • PROMPT DESIGN", "System Prompting", ["Chain-of-Thought", "Few-Shot", "ReAct Loop", "Eval Matrix"]),
        (248, "#38bdf8", "02 • LLM ENGINE", "Model Orchestration", ["Claude 3.7", "Gemini Vertex", "OpenAI API", "JSON Tools"]),
        (460, "#f472b6", "03 • INTERACTIVE UI", "Next-Gen Frontend", ["React / Vite", "TypeScript", "CSS Masks", "Web Audio"]),
        (672, "#4ade80", "04 • DATA & SHIP", "Full-Stack Systems", ["MongoDB", "SheetJS / DB", "Kotlin App", "Vercel / GH"]),
    ]

    cards_svg: list[str] = []
    for idx, (sx, col, step_tag, headline, pills) in enumerate(stages):
        dl = -0.5 * idx
        p_svg = []
        for pidx, plabel in enumerate(pills):
            px = sx + 12 + (pidx % 2) * 86
            py = 122 + (pidx // 2) * 26
            p_svg.append(
                f'<rect x="{px}" y="{py}" width="82" height="20" rx="5" fill="#131c2e" stroke="{col}" stroke-opacity="0.45"/>'
                f'<text x="{px+41}" y="{py+13}" text-anchor="middle" fill="#e2e8f0" font-family="\'Fira Code\', monospace" font-size="8.4">{esc(plabel)}</text>'
            )
        cards_svg.append(
            f'<rect class="cap-card" style="--dl:{dl:.2f}s" x="{sx}" y="68" width="192" height="114" rx="11" fill="#0d1526" stroke="{col}" stroke-width="1.3"/>'
            f'<text x="{sx+14}" y="86" fill="{col}" font-family="\'Fira Code\', monospace" font-size="9" font-weight="700">{esc(step_tag)}</text>'
            f'<text x="{sx+14}" y="106" fill="#f8fafc" font-family="\'Segoe UI\', sans-serif" font-size="13.5" font-weight="800">{esc(headline)}</text>'
            f'{"".join(p_svg)}'
        )

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>{ny_shared_defs(w, h, "pipeClip", 16)}</defs>
  <style>{css}</style>
  <g clip-path="url(#pipeClip)">
    <rect width="{w}" height="{h}" fill="url(#nyBg)"/>
    <circle cx="48" cy="48" r="4.2" fill="#4ade80"/>
    <text x="60" y="52" fill="#f8fafc" font-family="'Fira Code', monospace" font-size="12.5" font-weight="700">CORE ENGINEERING WORKFLOW • END-TO-END ARCHITECTURE</text>
    <rect x="652" y="37" width="212" height="22" rx="11" fill="#131c2e" stroke="#fbbf24" stroke-opacity="0.6"/>
    <text x="758" y="52" text-anchor="middle" fill="#fef08a" font-family="'Fira Code', monospace" font-size="10">AI PROMPT + INTERACTIVE WEB</text>

    <!-- Animated Signal Bus Behind Stage Cards -->
    <path id="capFlowPath" d="M 132,125 L 768,125" stroke="#fbbf24" stroke-opacity="0.32" stroke-width="2" stroke-dasharray="6 5" fill="none"/>
    <circle r="4.5" fill="#fef08a">
      <animateMotion dur="3.4s" repeatCount="indefinite"><mpath href="#capFlowPath"/></animateMotion>
    </circle>
    <circle r="4" fill="#38bdf8">
      <animateMotion dur="3.4s" begin="-1.7s" repeatCount="indefinite"><mpath href="#capFlowPath"/></animateMotion>
    </circle>

    {''.join(cards_svg)}

    <text x="450" y="201" text-anchor="middle" fill="#94a3b8" font-family="'Fira Code', monospace" font-size="9.5">PROMPT DESIGN  --&gt;  LLM INTEGRATION  --&gt;  REACTIVE WEB UI  --&gt;  SHIPPED LIVE APPS</text>

    {draw_firework(872, 192, "#fbbf24", "#38bdf8", 0.58, -1.1, 3.6)}
    {draw_party_balloons(22, 192, 0.65)}
    {celebration_particles_layer(w, h, seed=202712, count=22)}
    {newyear_frame_layer(w, h, scale=1.0, show_lights=True, top_thick=9, bot_thick=9)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#nyGoldBorder)" stroke-width="1.5"/>
</svg>"""


def build_all_project_cards() -> dict[str, str]:
    boq_icon = """
      <g stroke="#38bdf8" stroke-opacity="0.5" stroke-width="1.2">
        <rect x="42" y="66" width="74" height="74" fill="none" rx="4"/>
        <line x1="42" y1="86" x2="116" y2="86"/>
        <rect x="48" y="92" width="28" height="40" rx="3" fill="#38bdf8" fill-opacity="0.16"/>
        <rect x="82" y="92" width="28" height="18" rx="3" fill="#fbbf24" fill-opacity="0.22"/>
        <rect x="82" y="114" width="28" height="18" rx="3" fill="#4ade80" fill-opacity="0.22"/>
      </g>
      <rect class="scan-y" x="40" y="68" width="78" height="3" rx="1.5" fill="#fbbf24"/>
      <text x="79" y="80" text-anchor="middle" fill="#fef08a" font-family="monospace" font-size="8.5" font-weight="700">POS • OPS</text>"""
    boq_css = """
      @keyframes scanY { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(64px); } }
      .scan-y { animation: scanY 3s ease-in-out infinite; }"""

    rag_icon = """
      <line x1="54" y1="84" x2="102" y2="103" stroke="#a78bfa" stroke-width="1.4" opacity="0.6"/>
      <line x1="54" y1="122" x2="102" y2="103" stroke="#38bdf8" stroke-width="1.4" opacity="0.6"/>
      <line x1="54" y1="84" x2="54" y2="122" stroke="#f472b6" stroke-width="1.2" opacity="0.5"/>
      <circle cx="54" cy="84" r="7" fill="#1e1b4b" stroke="#a78bfa" stroke-width="1.8"/>
      <circle cx="54" cy="122" r="7" fill="#172554" stroke="#38bdf8" stroke-width="1.8"/>
      <circle class="node-p" cx="102" cy="103" r="10" fill="#311042" stroke="#fbbf24" stroke-width="2"/>
      <text x="102" y="106" text-anchor="middle" fill="#fef08a" font-family="monospace" font-size="8" font-weight="700">AI</text>"""
    rag_css = """
      @keyframes nodeP { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.18); } }
      .node-p { animation: nodeP 2.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }"""

    rt_icon = """
      <rect x="42" y="70" width="52" height="18" rx="6" fill="#0f766e" stroke="#2dd4bf" stroke-width="1.2"/>
      <rect x="66" y="96" width="52" height="18" rx="6" fill="#1e3a8a" stroke="#38bdf8" stroke-width="1.2"/>
      <rect class="msg-pop" x="42" y="122" width="60" height="18" rx="6" fill="#422006" stroke="#fbbf24" stroke-width="1.2"/>
      <circle cx="54" cy="131" r="2.2" fill="#fef08a"/><circle cx="62" cy="131" r="2.2" fill="#fef08a"/><circle cx="70" cy="131" r="2.2" fill="#fef08a"/>"""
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
            202761, "pBoqClip", "A2A Computers • Enterprise POS", "AI repair diagnostics, Kanban, POS & SheetJS DB",
            "Vanilla JS • Chart.js • SheetJS", "#38bdf8", boq_icon,
            draw_firework(402, 174, "#fbbf24", "#38bdf8", 0.72, -0.4, 3.6) + draw_badge_2027(42, 180, 0.7), boq_css
        ),
        "project-rag.svg": build_project_card(
            202762, "pRagClip", "Fridge to Fork • AI Recipes", "Turns fridge ingredients into instant AI recipes",
            "React • Vite • TypeScript • GenAI", "#fbbf24", rag_icon,
            draw_party_balloons(398, 172, 0.74) + draw_firework(36, 178, "#f472b6", "#fbbf24", 0.65, -1.3, 3.8), rag_css
        ),
        "project-realtime.svg": build_project_card(
            202763, "pRtClip", "AETHER • Encrypted Messenger", "Obsidian 1-to-1 E2E chat, voice notes & reactions",
            "React • WebSockets • Web Audio", "#2dd4bf", rt_icon,
            draw_champagne_toast(396, 174, 0.7) + draw_badge_2027(42, 180, 0.7), rt_css
        ),
        "project-workflow.svg": build_project_card(
            202764, "pWfClip", "TypeBlast • Speed Typing Arcade", "Retro arcade WPM challenge & accuracy tracking",
            "React • TypeScript • Tailwind CSS", "#4ade80", wf_icon,
            draw_firework(400, 174, "#4ade80", "#fef08a", 0.72, -2.0, 3.5) + draw_party_balloons(38, 174, 0.7), ""
        ),
        "mini-cardcraft.svg": build_mini_project_card(
            202765, "mCcClip", "LIVE APP 05 • GENAI STUDIO ↗", "CardCraft AI",
            "AI invitation & visiting card", "studio with 1,000+ styles",
            "React • GenAI • Canvas", "#f472b6",
            '<rect x="31" y="64" width="28" height="26" rx="4" fill="#311042" stroke="#f472b6" stroke-width="1.5"/>'
            '<path d="M 38,77 L 45,70 L 52,77 L 45,84 Z" fill="#fef08a"/>'
        ),
        "mini-magai.svg": build_mini_project_card(
            202766, "mMagClip", "LIVE APP 06 • EDITORIAL AI ↗", "Mag AI Publisher",
            "Auto-formats stories & photos", "into multi-page PDF layouts",
            "React • Editorial AI • PDF", "#fbbf24",
            '<rect x="32" y="63" width="26" height="28" rx="3" fill="#1e293b" stroke="#fbbf24" stroke-width="1.5"/>'
            '<line x1="37" y1="71" x2="53" y2="71" stroke="#fbbf24" stroke-width="2"/>'
            '<line x1="37" y1="77" x2="53" y2="77" stroke="#38bdf8" stroke-width="1.5"/>'
            '<line x1="37" y1="83" x2="48" y2="83" stroke="#94a3b8" stroke-width="1.5"/>'
        ),
        "mini-gamezone.svg": build_mini_project_card(
            202767, "mGzClip", "LIVE APP 07 • ARCADE HUB ↗", "Game Zone Portal",
            "Multiplayer .io, FPS & retro", "web games in responsive portal",
            "React • Vite • Arcade UI", "#38bdf8",
            '<rect x="30" y="67" width="30" height="20" rx="6" fill="#0f172a" stroke="#38bdf8" stroke-width="1.6"/>'
            '<circle cx="38" cy="77" r="2.5" fill="#fbbf24"/><circle cx="52" cy="75" r="2" fill="#4ade80"/><circle cx="52" cy="80" r="2" fill="#f472b6"/>'
        ),
        "mini-amal.svg": build_mini_project_card(
            202768, "mAmalClip", "VOICE AI REPO • GITHUB ↗", "AMAL (VOX TASK)",
            "Speak a task -> Gemini parses", "-> triggers 3 ringing alarms",
            "React • TS • Fastify • Gemini", "#4ade80",
            '<circle cx="45" cy="77" r="11" fill="#064e3b" stroke="#4ade80" stroke-width="1.6"/>'
            '<path d="M 45,70 V 78 L 50,81" stroke="#fef08a" stroke-width="1.8" stroke-linecap="round"/>'
        ),
        "mini-coupleverse.svg": build_mini_project_card(
            202769, "mCvClip", "3D VIRTUAL WORLD • REPO ↗", "CoupleVerse 3D",
            "Private real-time 3D world", "with shared Rocketbox avatars",
            "React • Three.js • SQLite", "#a78bfa",
            '<polygon points="45,63 57,72 52,88 38,88 33,72" fill="#1e1b4b" stroke="#a78bfa" stroke-width="1.6"/>'
            '<circle cx="45" cy="77" r="3" fill="#fef08a"/>'
        ),
        "mini-devhub.svg": build_mini_project_card(
            202770, "mDhClip", "AUTOMATION & KOTLIN • HUB ↗", "Dev Hub & Android",
            "AI prompt vault, live pulse &", "Kotlin 1:1 Chat / Workflow apps",
            "Python • Kotlin • GH Actions", "#38bdf8",
            '<path d="M 35,70 L 42,77 L 35,84 M 44,84 H 55" stroke="#fbbf24" stroke-width="2" stroke-linecap="round"/>'
        ),
    }


def build_activity_bar(data: dict[str, Any]) -> str:
    w, h = 900, 290
    css = ny_shared_css(h) + """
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
                f'<text x="{bx+5.5:.1f}" y="{bar_base_y - bh - 5}" text-anchor="middle" fill="#fef08a" font-family="monospace" font-size="8.5" font-weight="700">{cnt}</text>'
            )

    recent_cards: list[str] = []
    for idx, repo in enumerate(data["recent_repos"][:3]):
        rx = 608
        ry = 76 + idx * 34
        dot_col = LANG_COLORS.get(repo["lang"], "#fbbf24")
        rname = clip_text(repo["name"], 21)
        recent_cards.append(
            f'<rect x="{rx}" y="{ry}" width="252" height="28" rx="7" fill="#111a2e" stroke="#233250"/>'
            f'<circle cx="{rx+13}" cy="{ry+14}" r="3.5" fill="{dot_col}"/>'
            f'<text x="{rx+23}" y="{ry+18}" fill="#f1f5f9" font-family="\'Fira Code\', monospace" font-size="10.2" font-weight="600">{esc(rname)}</text>'
            f'<text x="{rx+242}" y="{ry+18}" text-anchor="end" fill="#fbbf24" font-family="\'Fira Code\', monospace" font-size="10">{esc(repo["pushed"])}</text>'
        )

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    {ny_shared_defs(w, h, "actClip", 16)}
    <clipPath id="eqZoneClip">
      <rect x="40" y="76" width="554" height="92" rx="10"/>
    </clipPath>
    <linearGradient id="eqMidGrad" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#0284c7"/>
      <stop offset="100%" stop-color="#7dd3fc"/>
    </linearGradient>
    <linearGradient id="eqHighGrad" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="50%" stop-color="#fbbf24"/>
      <stop offset="100%" stop-color="#fef08a"/>
    </linearGradient>
    <linearGradient id="scanGlow" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#fef08a" stop-opacity="0.2"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>{css}</style>

  <g clip-path="url(#actClip)">
    <rect width="{w}" height="{h}" fill="url(#nyBg)"/>

    <circle cx="52" cy="52" r="4.5" fill="#4ade80" class="live-dot"/>
    <text x="65" y="56" fill="#f8fafc" font-family="'Fira Code', monospace" font-size="13" font-weight="700">LIVE REPOSITORY ACTIVITY BAR</text>
    <rect x="330" y="41" width="276" height="22" rx="11" fill="#131c2e" stroke="#fbbf24" stroke-opacity="0.55"/>
    <text x="468" y="56" text-anchor="middle" fill="#fef08a" font-family="'Fira Code', monospace" font-size="10.5">CONNECTED: Ajeesh-iv/Ajeesh-iv • main</text>
    <text x="854" y="56" text-anchor="end" fill="#94a3b8" font-family="'Fira Code', monospace" font-size="10.5">Synced {esc(data['updated_utc'])}</text>

    <rect x="40" y="76" width="554" height="106" rx="10" fill="#0d1526" stroke="#1e293b" stroke-width="1.2"/>
    <line x1="48" y1="112" x2="586" y2="112" stroke="#1e293b" stroke-dasharray="3 4" stroke-width="0.8"/>
    <line x1="48" y1="136" x2="586" y2="136" stroke="#1e293b" stroke-dasharray="3 4" stroke-width="0.8"/>
    <g clip-path="url(#eqZoneClip)">
      {''.join(bars_svg)}
      <rect class="eq-scan" x="40" y="76" width="76" height="92" fill="url(#scanGlow)"/>
    </g>
    <text x="50" y="176" fill="#64748b" font-family="'Fira Code', monospace" font-size="9.5">30 DAYS AGO</text>
    <text x="317" y="176" text-anchor="middle" fill="#fef08a" font-family="'Fira Code', monospace" font-size="9.5">LAST 30-DAY CONTRIBUTION PULSE ({data['contribs']} YEARLY)</text>
    <text x="584" y="176" text-anchor="end" fill="#4ade80" font-family="'Fira Code', monospace" font-size="9.5">2027</text>

    <text x="608" y="71" fill="#fbbf24" font-family="'Fira Code', monospace" font-size="10.5" font-weight="700">RECENT REPO PUSHES</text>
    {''.join(recent_cards)}

    <!-- Bottom: Connected Commit & Push Sync Rail with Golden 2027 Firework Rocket -->
    <rect x="40" y="198" width="820" height="58" rx="11" fill="#111a2e" stroke="#253554" stroke-width="1.2"/>
    <text x="58" y="218" fill="#fef08a" font-family="'Fira Code', monospace" font-size="10.5" font-weight="700">2027 AUTO-SYNC PIPELINE (EASY COMMIT &amp; PUSH)</text>
    <text x="842" y="218" text-anchor="end" fill="#4ade80" font-family="'Fira Code', monospace" font-size="10.5">● WORKFLOW ACTIVE</text>

    <line x1="66" y1="238" x2="742" y2="238" stroke="#1e293b" stroke-width="4" stroke-linecap="round"/>
    <line x1="66" y1="238" x2="742" y2="238" stroke="#fbbf24" stroke-opacity="0.45" stroke-width="2" stroke-dasharray="6 6"/>
    <!-- Animated Golden Firework Rocket Packet -->
    <g transform="translate(66, 238)">
      <g class="pkt-run">
        <polygon points="10,0 -4,-4 -4,4" fill="#fbbf24"/>
        <polygon points="-4,-2 -11,0 -4,2" fill="#f472b6"/>
        <circle cx="10" cy="0" r="2.2" fill="#ffffff"/>
      </g>
    </g>

    <circle cx="66" cy="238" r="5" fill="#38bdf8"/><text x="77" y="242" fill="#e2e8f0" font-family="monospace" font-size="10">Workspace</text>
    <circle cx="230" cy="238" r="5" fill="#a78bfa"/><text x="241" y="242" fill="#e2e8f0" font-family="monospace" font-size="10">git commit</text>
    <circle cx="400" cy="238" r="5" fill="#fbbf24"/><text x="411" y="242" fill="#e2e8f0" font-family="monospace" font-size="10">git push</text>
    <circle cx="566" cy="238" r="5" fill="#f472b6"/><text x="577" y="242" fill="#e2e8f0" font-family="monospace" font-size="10">GH Actions</text>
    <circle cx="742" cy="238" r="5" fill="#4ade80"/><text x="753" y="242" fill="#4ade80" font-family="monospace" font-size="10" font-weight="700">Live SVG</text>

    {draw_firework(872, 180, "#fbbf24", "#38bdf8", 0.65, -0.9, 3.6)}
    {draw_badge_2027(22, 260, 0.65)}
    {celebration_particles_layer(w, h, seed=20277, count=28)}
    {newyear_frame_layer(w, h, scale=1.02, show_lights=True, top_thick=10, bot_thick=10)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#nyGoldBorder)" stroke-width="1.5"/>
</svg>"""


def build_stats_hud(data: dict[str, Any]) -> str:
    w, h = 900, 290
    css = ny_shared_css(h) + """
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
    shown_langs = list(data["top_langs"][:6])
    shown_pct_total = 0.0
    for idx, (lname, pct, lcol) in enumerate(shown_langs):
        seg = (pct / 100.0) * circ
        donut_segs.append(
            f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="{lcol}" stroke-width="12" '
            f'stroke-dasharray="{max(1.5, seg - 1.2):.2f} {circ:.2f}" stroke-dashoffset="{-offset:.2f}" stroke-linecap="butt"/>'
        )
        offset += seg
        shown_pct_total += pct
        ry = 102 + idx * 24
        lang_rows.append(
            f'<circle cx="48" cy="{ry}" r="4.2" fill="{lcol}"/>'
            f'<text x="60" y="{ry+4}" fill="#e2e8f0" font-family="\'Segoe UI\', sans-serif" font-size="11.2" font-weight="600">{esc(lname)}</text>'
            f'<text x="176" y="{ry+4}" text-anchor="end" fill="#94a3b8" font-family="\'Fira Code\', monospace" font-size="10.8">{pct:.1f}%</text>'
        )
    if shown_pct_total < 99.6:
        rem_seg = ((100.0 - shown_pct_total) / 100.0) * circ
        donut_segs.append(
            f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="#475569" stroke-width="12" '
            f'stroke-dasharray="{max(1.5, rem_seg - 1.0):.2f} {circ:.2f}" stroke-dashoffset="{-offset:.2f}" stroke-linecap="butt"/>'
        )

    trophy_icons = [
        '<path d="M -7,-7 H 7 V -2 A 7,7 0 0,1 -7,-2 Z M -10,-6 H -7 V -2 Q -10,-2 -10,-6 Z M 7,-6 H 10 Q 10,-2 7,-2 Z M 0,5 V 9 M -4,9 H 4" stroke="#fbbf24" stroke-width="1.6" fill="none" stroke-linecap="round"/>',
        '<polygon points="0,-9 2.6,-3 9,-2.5 4,1.8 5.6,8 0,4.6 -5.6,8 -4,1.8 -9,-2.5 -2.6,-3" fill="#fbbf24"/>',
        '<path d="M 0,-9 L 2.2,-2.2 L 9,0 L 2.2,2.2 L 0,9 L -2.2,2.2 L -9,0 L -2.2,-2.2 Z" fill="#38bdf8"/><circle cx="0" cy="0" r="2.2" fill="#fef08a"/>',
        '<path d="M 1,-9 L -6,1 H 0 L -2,9 L 6,-1 H 0 Z" fill="#4ade80"/>',
    ]

    trophies = [
        (trophy_icons[0], "20+ Repos", f"{data['repos']} Public", "#fbbf24"),
        (trophy_icons[1], "Star Magnet", f"{data['stars']} Stars", "#f472b6"),
        (trophy_icons[2], "2027 Ready", f"{data['contribs']} Contribs", "#38bdf8"),
        (trophy_icons[3], "Live Deployed", "7 Portfolio Apps", "#4ade80"),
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
            f'<circle cx="{tx+100}" cy="{ty+14}" r="2" fill="#fef08a" class="twinkle" style="--dl:{dl:.2f}s"/>'
        )

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    {ny_shared_defs(w, h, "statsClip", 16)}
  </defs>
  <style>{css}</style>
  <g clip-path="url(#statsClip)">
    <rect width="{w}" height="{h}" fill="url(#nyBg)"/>

    <rect x="34" y="44" width="286" height="214" rx="13" fill="#0d1526" stroke="#1e293b"/>
    <text x="50" y="70" fill="#7dd3fc" font-family="'Fira Code', monospace" font-size="12" font-weight="700">MOST USED LANGUAGES</text>
    {''.join(lang_rows)}
    <g transform="translate(252, 160)">
      <circle cx="0" cy="0" r="{r}" stroke="#1e293b" stroke-width="12" fill="none"/>
      <g class="donut-rot">{''.join(donut_segs)}</g>
      <text x="0" y="4" text-anchor="middle" fill="#fef08a" font-family="'Fira Code', monospace" font-size="11" font-weight="700">2027</text>
    </g>

    <rect x="334" y="44" width="268" height="214" rx="13" fill="#0d1526" stroke="#1e293b"/>
    <text x="468" y="70" text-anchor="middle" fill="#fef08a" font-family="'Fira Code', monospace" font-size="12" font-weight="700">CONTRIBUTION TELEMETRY</text>

    <circle cx="468" cy="146" r="52" stroke="#1e293b" stroke-width="10" fill="none"/>
    <circle class="ring-gl" cx="468" cy="146" r="52" stroke="#fbbf24" stroke-width="6" stroke-dasharray="248 327" stroke-linecap="round" transform="rotate(-90 468 146)" fill="none"/>
    <text x="468" y="144" text-anchor="middle" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="26" font-weight="800">{data['contribs']}</text>
    <text x="468" y="162" text-anchor="middle" fill="#fef08a" font-family="'Fira Code', monospace" font-size="10.5">CONTRIBS / YR</text>

    <text x="388" y="226" text-anchor="middle" fill="#4ade80" font-family="'Segoe UI', sans-serif" font-size="15" font-weight="800">{data['active_days']}</text>
    <text x="388" y="241" text-anchor="middle" fill="#94a3b8" font-family="sans-serif" font-size="10">Active Days</text>
    <text x="468" y="226" text-anchor="middle" fill="#fbbf24" font-family="'Segoe UI', sans-serif" font-size="15" font-weight="800">{data['longest_streak']}d</text>
    <text x="468" y="241" text-anchor="middle" fill="#94a3b8" font-family="sans-serif" font-size="10">Best Streak</text>
    <text x="548" y="226" text-anchor="middle" fill="#38bdf8" font-family="'Segoe UI', sans-serif" font-size="15" font-weight="800">{data['followers']}</text>
    <text x="548" y="241" text-anchor="middle" fill="#94a3b8" font-family="sans-serif" font-size="10">Followers</text>

    <rect x="614" y="44" width="252" height="214" rx="13" fill="#0d1526" stroke="#1e293b"/>
    <text x="740" y="70" text-anchor="middle" fill="#fbbf24" font-family="'Fira Code', monospace" font-size="12" font-weight="700">NEW YEAR 2027 TROPHIES</text>
    {''.join(trophy_svg)}

    {draw_firework(874, 250, "#fbbf24", "#f472b6", 0.65, -1.4, 3.6)}
    {draw_party_balloons(22, 248, 0.72)}
    {celebration_particles_layer(w, h, seed=20278, count=28)}
    {newyear_frame_layer(w, h, scale=1.02, show_lights=True, top_thick=10, bot_thick=10)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#nyGoldBorder)" stroke-width="1.5"/>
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
    css = ny_shared_css(h)
    raw_snk = load_raw_snake_svg()

    snk_style = ""
    snk_body = ""
    if raw_snk:
        m_style = re.search(r"<style>(.*?)</style>", raw_snk, re.S)
        m_rects = re.search(r"</style>\s*(.*)\s*</svg>", raw_snk, re.S)
        if m_style and m_rects:
            snk_style = m_style.group(1)
            # Recolor contribution grid into midnight navy & champagne-gold fireworks, and golden 2027 snake
            ny_vars = (
                ":root{--cb:#0b1324;--cs:#fbbf24;--ce:#0f172a;--c0:#132038;"
                "--c1:#0c4a6e;--c2:#0284c7;--c3:#fbbf24;--c4:#fef08a}"
            )
            snk_style = re.sub(r":root\{[^}]+\}", ny_vars, snk_style, count=1)
            snk_style += (
                ".s.s0{fill:#fbbf24 !important;stroke:#ffffff;stroke-width:1px;}"
                ".s.s1{fill:#fef08a !important;}"
                ".s.s2{fill:#38bdf8 !important;}"
                ".s.s3{fill:#f472b6 !important;}"
            )
            snk_body = m_rects.group(1)

    if not snk_body:
        cells = []
        for col in range(52):
            for row in range(7):
                lvl_col = "#132038" if (col + row) % 5 else "#fbbf24"
                cells.append(f'<rect x="{col*16}" y="{row*16}" width="12" height="12" rx="2" fill="{lvl_col}"/>')
        snk_style += (
            "@keyframes fbSnake{0%{transform:translate(0px,0px)}50%{transform:translate(760px,48px)}100%{transform:translate(0px,0px)}}"
            ".fb-s{animation:fbSnake 14s linear infinite;}"
        )
        snk_body = "".join(cells) + '<rect class="fb-s" x="0" y="0" width="16" height="14" rx="4" fill="#fbbf24"/>'

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>{ny_shared_defs(w, h, "winSnkClip", 16)}</defs>
  <style>{css}\n{snk_style}</style>
  <g clip-path="url(#winSnkClip)">
    <rect width="{w}" height="{h}" fill="url(#nyBg)"/>

    <circle cx="50" cy="48" r="4.5" fill="#fbbf24"/>
    <text x="64" y="52" fill="#fef08a" font-family="'Fira Code', monospace" font-size="12.5" font-weight="700">NEW YEAR 2027 CONTRIBUTION SNAKE</text>
    <text x="854" y="52" text-anchor="end" fill="#7dd3fc" font-family="'Fira Code', monospace" font-size="10.5">GOLDEN FIREWORK SNAKE • COMMITS ({data['contribs']}/YR)</text>

    <rect x="28" y="64" width="844" height="174" rx="12" fill="#0b1222" stroke="#1e293b" stroke-width="1.2"/>
    <g transform="translate(46, 86) scale(0.93)">
      {snk_body}
    </g>

    {draw_champagne_toast(50, 224, 0.68)}
    {draw_firework(850, 224, "#fbbf24", "#f472b6", 0.72, -1.1, 3.6)}
    {draw_badge_2027(450, 48, 0.76)}

    {celebration_particles_layer(w, h, seed=20279, count=28)}
    {newyear_frame_layer(w, h, scale=1.02, show_lights=True, top_thick=10, bot_thick=10)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#nyGoldBorder)" stroke-width="1.5"/>
</svg>"""


def build_footer_snow() -> str:
    w, h = 900, 190
    css = ny_shared_css(h) + """
    @keyframes footerGlow {
      0%, 100% { opacity: 0.65; }
      50%      { opacity: 1; }
    }
    .f-glow { animation: footerGlow 4s ease-in-out infinite; }"""
    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    {ny_shared_defs(w, h, "footClip", 16)}
    <linearGradient id="footAurora" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.1"/>
      <stop offset="50%" stop-color="#38bdf8" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="#f472b6" stop-opacity="0.12"/>
    </linearGradient>
  </defs>
  <style>{css}</style>
  <g clip-path="url(#footClip)">
    <rect width="{w}" height="{h}" fill="url(#nyBg)"/>
    <path class="f-glow" d="M 0,115 Q 230,40 460,102 T 900,65 L 900,190 L 0,190 Z" fill="url(#footAurora)"/>
    <path d="M 0,152 Q 210,126 450,150 T 900,140 L 900,190 L 0,190 Z" fill="#131c2e"/>

    <!-- Fireworks & City Skyline Silhouette -->
    {draw_firework(112, 82, "#fbbf24", "#f472b6", 1.05, -0.3, 3.6)}
    {draw_firework(238, 66, "#38bdf8", "#fef08a", 0.78, -1.7, 3.9)}
    {draw_firework(786, 80, "#4ade80", "#fbbf24", 1.05, -0.9, 3.7)}
    {draw_firework(666, 66, "#f472b6", "#38bdf8", 0.78, -2.2, 4.0)}

    <!-- Left & Right Celebration Icons -->
    {draw_champagne_toast(108, 146, 0.85)}
    {draw_party_balloons(792, 144, 0.88)}

    <text x="450" y="82" text-anchor="middle" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="19" font-weight="700">"Always learning, always building."</text>
    <text x="450" y="110" text-anchor="middle" fill="#fef08a" font-family="'Fira Code', monospace" font-size="12.5" font-weight="700">HAPPY NEW YEAR 2027 • AJEESH I V • KEEP SHIPPING</text>
    {draw_badge_2027(450, 140, 0.92)}

    {celebration_particles_layer(w, h, seed=202710, count=34)}
    {newyear_frame_layer(w, h, scale=1.02, show_lights=True, top_thick=10, bot_thick=10)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#nyGoldBorder)" stroke-width="1.5"/>
</svg>"""


def build_credentials_board() -> str:
    """Visual Academic Education & All 7 Verified Certifications showcase SVG."""
    w, h = 900, 320
    css = ny_shared_css(h) + """
    @keyframes certGlow {
      0%, 100% { stroke-opacity: 0.42; }
      50%      { stroke-opacity: 0.92; }
    }
    .cert-glow { animation: certGlow 3.6s ease-in-out var(--dl, 0s) infinite; }"""

    certs_left = [
        ("Claude Cowork", "Anthropic AI Academy • ANTH-COWORK-882", "#fbbf24"),
        ("Prompt Design in Vertex AI", "Google Cloud • GCP-VAI-2026", "#38bdf8"),
        ("Prompt Eng. for Generative AI", "Generative AI Track • PE-GAI-501", "#f472b6"),
        ("LLM Integration & Agents", "AI App Engineering • LLM-INT-770", "#a78bfa"),
    ]
    certs_right = [
        ("CRUD Operations in MongoDB", "MongoDB University • MDB-CRUD-941", "#4ade80"),
        ("Modern Responsive Web Dev", "Frontend Architecture • WEB-DEV-330", "#38bdf8"),
        ("Digital Application Fund. (STEM)", "STEM Accredited • STEM-DAF-102", "#fbbf24"),
    ]

    cert_items: list[str] = []
    for idx, (title, sub, col) in enumerate(certs_left):
        cy = 104 + idx * 41
        dl = -0.35 * idx
        cert_items.append(
            f'<rect class="cert-glow" style="--dl:{dl:.2f}s" x="332" y="{cy}" width="256" height="35" rx="8" fill="#131c2e" stroke="{col}" stroke-width="1.1"/>'
            f'<circle cx="345" cy="{cy+13}" r="3.2" fill="{col}"/>'
            f'<text x="355" y="{cy+16}" fill="#f8fafc" font-family="\'Segoe UI\', sans-serif" font-size="11" font-weight="700">{esc(title)}</text>'
            f'<text x="355" y="{cy+29}" fill="#94a3b8" font-family="\'Fira Code\', monospace" font-size="8.6">{esc(sub)}</text>'
        )
    for idx, (title, sub, col) in enumerate(certs_right):
        cy = 104 + idx * 41
        dl = -0.35 * (idx + 4)
        cert_items.append(
            f'<rect class="cert-glow" style="--dl:{dl:.2f}s" x="598" y="{cy}" width="256" height="35" rx="8" fill="#131c2e" stroke="{col}" stroke-width="1.1"/>'
            f'<circle cx="611" cy="{cy+13}" r="3.2" fill="{col}"/>'
            f'<text x="621" y="{cy+16}" fill="#f8fafc" font-family="\'Segoe UI\', sans-serif" font-size="11" font-weight="700">{esc(title)}</text>'
            f'<text x="621" y="{cy+29}" fill="#94a3b8" font-family="\'Fira Code\', monospace" font-size="8.6">{esc(sub)}</text>'
        )

    # Bottom right summary slot matching height
    cert_items.append(
        '<rect x="598" y="227" width="256" height="35" rx="8" fill="#0f291e" stroke="#4ade80" stroke-opacity="0.7" stroke-width="1.2"/>'
        '<circle cx="611" cy="244" r="3.5" fill="#4ade80"/>'
        '<text x="622" y="242" fill="#4ade80" font-family="\'Fira Code\', monospace" font-size="10.2" font-weight="700">ALL 7 CREDENTIALS VERIFIED</text>'
        '<text x="622" y="254" fill="#cbd5e1" font-family="\'Fira Code\', monospace" font-size="8.6">4 AI &amp; LLM  •  3 Web, NoSQL &amp; STEM</text>'
    )

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>{ny_shared_defs(w, h, "credClip", 16)}</defs>
  <style>{css}</style>
  <g clip-path="url(#credClip)">
    <rect width="{w}" height="{h}" fill="url(#nyBg)"/>

    <circle cx="48" cy="48" r="4.2" fill="#4ade80"/>
    <text x="60" y="52" fill="#f8fafc" font-family="'Fira Code', monospace" font-size="12.5" font-weight="700">ACADEMIC FOUNDATION &amp; VERIFIED CERTIFICATIONS</text>
    <rect x="650" y="37" width="216" height="22" rx="11" fill="#131c2e" stroke="#fbbf24" stroke-opacity="0.6"/>
    <text x="758" y="52" text-anchor="middle" fill="#fef08a" font-family="'Fira Code', monospace" font-size="10">S.T. HINDU COLLEGE • 07 CERTS</text>

    <!-- Left Panel: Collegiate Education & Research -->
    <rect x="34" y="66" width="272" height="212" rx="13" fill="#0d1526" stroke="#1e293b"/>
    <text x="50" y="88" fill="#7dd3fc" font-family="'Fira Code', monospace" font-size="11.2" font-weight="700">EDUCATION &amp; RESEARCH</text>

    <rect x="46" y="102" width="248" height="78" rx="9" fill="#131c2e" stroke="#38bdf8" stroke-opacity="0.52"/>
    <text x="58" y="119" fill="#4ade80" font-family="'Fira Code', monospace" font-size="9" font-weight="700">EDU-01 • FOUNDATIONAL DEGREE</text>
    <text x="58" y="137" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="13.5" font-weight="800">S.T. Hindu College</text>
    <text x="58" y="153" fill="#cbd5e1" font-family="'Segoe UI', sans-serif" font-size="10.2">Nagercoil, Tamil Nadu, India</text>
    <text x="58" y="169" fill="#94a3b8" font-family="'Fira Code', monospace" font-size="9.2">Comp. Logic • Algorithms • Data Struct.</text>

    <rect x="46" y="188" width="248" height="78" rx="9" fill="#131c2e" stroke="#fbbf24" stroke-opacity="0.52"/>
    <text x="58" y="205" fill="#fbbf24" font-family="'Fira Code', monospace" font-size="9" font-weight="700">EDU-02 • ACTIVE SPECIALIZATION</text>
    <text x="58" y="223" fill="#f8fafc" font-family="'Segoe UI', sans-serif" font-size="13" font-weight="800">AI &amp; Next-Gen Web Eng.</text>
    <text x="58" y="239" fill="#cbd5e1" font-family="'Segoe UI', sans-serif" font-size="10.2">Autonomous Research &amp; Dev Community</text>
    <text x="58" y="255" fill="#94a3b8" font-family="'Fira Code', monospace" font-size="9.2">LLM Tuning • Agents • Token Economics</text>

    <!-- Right Panel: All 7 Certifications -->
    <rect x="318" y="66" width="548" height="212" rx="13" fill="#0d1526" stroke="#1e293b"/>
    <text x="334" y="88" fill="#fef08a" font-family="'Fira Code', monospace" font-size="11.2" font-weight="700">VERIFIED CERTIFICATIONS (AI/LLM + WEB/DB)</text>
    {''.join(cert_items)}

    {draw_firework(872, 260, "#fbbf24", "#38bdf8", 0.65, -0.8, 3.6)}
    {draw_party_balloons(22, 258, 0.72)}
    {celebration_particles_layer(w, h, seed=202711, count=26)}
    {newyear_frame_layer(w, h, scale=1.02, show_lights=True, top_thick=10, bot_thick=10)}
  </g>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" stroke="url(#nyGoldBorder)" stroke-width="1.5"/>
</svg>"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    data = fetch_live_github_data()
    avatar_uri = get_avatar_data_uri()

    outputs: dict[str, str] = {
        "hero-banner.svg": build_hero_banner(data),
        "countdown-2027.svg": build_countdown_2027(),
        "snow-divider.svg": build_snow_divider(seed=77),
        "card-interfaces.svg": build_card_interfaces(),
        "card-mindset.svg": build_card_mindset(),
        "capabilities-pipeline.svg": build_capabilities_pipeline(),
        "tech-orbit.svg": build_tech_orbit(),
        "credentials-board.svg": build_credentials_board(),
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
