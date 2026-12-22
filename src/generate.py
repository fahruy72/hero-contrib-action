import json
import math
import os
import urllib.request
import xml.etree.ElementTree as ET

USERNAME = (os.environ.get("INPUT_USER") or os.environ.get("GITHUB_OWNER") or "fahruy72").strip()
TOKEN = (os.environ.get("GITHUB_TOKEN") or "").strip()
HERO_NAME = (os.environ.get("INPUT_HERO") or "spiderman").strip().lower()
THEME = (os.environ.get("INPUT_THEME") or "transparent").strip().lower()
SPEED = (os.environ.get("INPUT_SPEED") or "fast").strip().lower()
OUT_PATH = (os.environ.get("INPUT_OUTPUT") or "dist/hero-contribution.svg").strip()

DUR = 8.0 if SPEED != "normal" else 14.0

LEVEL_COLORS = {
    "NONE": "#161b22",
    "FIRST_QUARTILE": "#0e4429",
    "SECOND_QUARTILE": "#006d32",
    "THIRD_QUARTILE": "#26a641",
    "FOURTH_QUARTILE": "#39d353",
}

HEROES = {
    "spiderman": {
        "beam": "#e0f2fe",
        "dot": "#38bdf8",
        "sense": "#fde047",
        "pal": {
            ".": None, "K": "#05070b", "R": "#ef4444", "r": "#b91c1c",
            "B": "#2563eb", "W": "#ffffff", "c": "#bae6fd", "Y": "#38bdf8",
        },
        "grid": [
            "................",
            "......KKKKKK....",
            ".....KRRRRRRK...",
            "....KRRKWWKKRK..",
            "....KRRKcWWKRK..",
            "....KRRRKKKKK...",
            "..KK.KRRRRKYYK..",
            ".KrrKBBBBBRRRK..",
            ".KKKBBBBBRRKK...",
            "...KBBKKBBRK....",
            "..KBBK..KBBK....",
            ".KRRK....KRRK...",
            ".KKKK....KKKK...",
            "................",
        ],
    },
    "ironman": {
        "beam": "#fef08a",
        "dot": "#38bdf8",
        "sense": "#38bdf8",
        "pal": {
            ".": None, "K": "#05070b", "R": "#dc2626", "G": "#facc15",
            "g": "#ca8a04", "C": "#38bdf8", "W": "#ffffff",
        },
        "grid": [
            "................",
            "......KKKKKK....",
            ".....KRRRRRRK...",
            "....KRRGGGGGRK..",
            "....KRGGWWGGRK..",
            "....KRRGGGGGK...",
            "..KK.KRRRRRKK...",
            ".KRRKRRCWRRGGK..",
            ".KKKRRRRRRRKK...",
            "...KRRKKRRGK....",
            "..KRRK..KRRK....",
            ".KGGK....KGGK...",
            ".KKKK....KKKK...",
            "................",
        ],
    },
    "batman": {
        "beam": "#94a3b8",
        "dot": "#facc15",
        "sense": "#facc15",
        "pal": {
            ".": None, "K": "#05070b", "D": "#1e293b", "d": "#0f172a",
            "G": "#475569", "Y": "#facc15", "W": "#ffffff", "S": "#cbd5e1",
        },
        "grid": [
            "......K....K....",
            "......KK..KK....",
            ".....KDDDDDDK...",
            "....KDDKWWKDDK..",
            "....KDDKKKKDDK..",
            "..KK.KDDDDDDK...",
            ".KddKKGGGGGGKK..",
            "KddddKGGYYGGK...",
            "KdddKGGGGGGKK...",
            ".KK.KDDKKDDK....",
            "...KDDK..KDDK...",
            "..KDDK....KDDK..",
            "..KKKK....KKKK..",
            "................",
        ],
    },
    "cyberpunk": {
        "beam": "#2dd4bf",
        "dot": "#f43f5e",
        "sense": "#2dd4bf",
        "pal": {
            ".": None, "K": "#05070b", "V": "#7c3aed", "P": "#f43f5e",
            "C": "#2dd4bf", "D": "#1e293b", "W": "#ffffff",
        },
        "grid": [
            "................",
            "......KKKKKK....",
            ".....KVVVVVVK...",
            "....KVVCCCCCVK..",
            "....KVVWWWWCVK..",
            "....KVVKKKKKK...",
            "..KK.KDDDDDKPK..",
            ".KDDKDDDDDDPPK..",
            ".KKKDDDDDDDKK...",
            "...KDDKKDDVK....",
            "..KDDK..KDDK....",
            ".KCCK....KCCK...",
            ".KKKK....KKKK...",
            "................",
        ],
    },
}

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            contributionLevel
          }
        }
      }
    }
  }
}
"""

def fetch_calendar(login, token):
    if not token:
        raise RuntimeError("GITHUB_TOKEN is required")
    payload = json.dumps({"query": QUERY, "variables": {"login": login}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "hero-contrib-action",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]

def build_hero_svg(hero_cfg, px_size=2):
    pal = hero_cfg["pal"]
    grid = hero_cfg["grid"]
    out = []
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            col = pal.get(ch)
            if col:
                out.append(f'<rect x="{x*px_size}" y="{y*px_size}" width="{px_size}" height="{px_size}" fill="{col}"/>')
    return "".join(out)

def main():
    hero_cfg = HEROES.get(HERO_NAME, HEROES["spiderman"])
    cal = fetch_calendar(USERNAME, TOKEN)
    weeks = cal["weeks"][-53:]

    cell = 12
    gap = 3
    step = cell + gap
    gx0 = 52
    gy0 = 32
    num_weeks = max(len(weeks), 1)

    all_green_days = []
    for w_idx, week in enumerate(weeks):
        for d_idx, day in enumerate(week["contributionDays"]):
            if day["contributionCount"] > 0:
                tx = gx0 + w_idx * step + cell // 2
                ty = gy0 + d_idx * step + cell // 2
                all_green_days.append((w_idx, d_idx, tx, ty))

    if len(all_green_days) >= 6:
        indices = [round(i * (len(all_green_days) - 1) / 5) for i in range(6)]
        hop_targets = [all_green_days[i] for i in indices]
    elif len(all_green_days) >= 2:
        hop_targets = all_green_days
    else:
        hop_targets = [
            (8, 3, gx0 + 8 * step + 6, gy0 + 3 * step + 6),
            (20, 2, gx0 + 20 * step + 6, gy0 + 2 * step + 6),
            (32, 4, gx0 + 32 * step + 6, gy0 + 4 * step + 6),
            (46, 2, gx0 + 46 * step + 6, gy0 + 2 * step + 6),
        ]

    start_pct = 10.0
    end_pct = 90.0
    n_hops = len(hop_targets)
    slot = (end_pct - start_pct) / n_hops

    hero_kf = [f"0%, {start_pct:.2f}% {{ transform: translate(16px, 100px); }}"]
    web_lines_svg = []
    spark_svg = []
    week_hit_pct = {}

    prev_sx, prev_sy = 16.0, 100.0
    for idx, (w_idx, d_idx, tx, ty) in enumerate(hop_targets):
        t0 = start_pct + idx * slot
        t_shoot = t0 + slot * 0.14
        t_land = t0 + slot * 0.70
        t_rest = t0 + slot * 0.96

        sx = float(tx - 16)
        sy = float(ty - 24)

        arc_steps = 5
        wx_vals = [f"{prev_sx + 24:.1f}", f"{prev_sx + 24:.1f}"]
        wy_vals = [f"{prev_sy + 14:.1f}", f"{prev_sy + 14:.1f}"]
        w_kts = ["0", f"{t_shoot / 100.0:.4f}"]

        hero_kf.append(f"{t_shoot:.2f}% {{ transform: translate({prev_sx:.1f}px, {prev_sy:.1f}px); }}")
        for s in range(1, arc_steps + 1):
            u = s / arc_steps
            pct = t_shoot + (t_land - t_shoot) * u
            cur_x = prev_sx + (sx - prev_sx) * u
            cur_y = prev_sy + (sy - prev_sy) * u - 28.0 * math.sin(math.pi * u)
            hero_kf.append(f"{pct:.2f}% {{ transform: translate({cur_x:.1f}px, {cur_y:.1f}px); }}")
            wx_vals.append(f"{cur_x + 24:.1f}")
            wy_vals.append(f"{cur_y + 14:.1f}")
            w_kts.append(f"{pct / 100.0:.4f}")

        hero_kf.append(f"{t_rest:.2f}% {{ transform: translate({sx:.1f}px, {sy:.1f}px); }}")
        wx_vals.append(f"{sx + 24:.1f}")
        wy_vals.append(f"{sy + 14:.1f}")
        w_kts.append("1")

        kt_shoot = round(t_shoot / 100.0, 4)
        kt_land = round(t_land / 100.0, 4)
        kt_off = min(0.99, round((t_land + 0.3) / 100.0, 4))

        web_lines_svg.append(
            f'<g opacity="0">'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{kt_shoot};{min(kt_shoot+0.005, kt_land):.4f};{kt_land};{kt_off};1" dur="{DUR}s" repeatCount="indefinite"/>'
            f'<line x1="{prev_sx + 24:.1f}" y1="{prev_sy + 14:.1f}" x2="{tx}" y2="{ty}" stroke="{hero_cfg["beam"]}" stroke-width="2.2" stroke-linecap="round">'
            f'<animate attributeName="x1" values="{";".join(wx_vals)}" keyTimes="{";".join(w_kts)}" dur="{DUR}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y1" values="{";".join(wy_vals)}" keyTimes="{";".join(w_kts)}" dur="{DUR}s" repeatCount="indefinite"/>'
            f'</line>'
            f'<circle cx="{tx}" cy="{ty}" r="4.5" fill="{hero_cfg["dot"]}"/>'
            f'</g>'
        )

        spark_svg.append(
            f'<g opacity="0">'
            f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{kt_land};{min(kt_land+0.02, 0.98):.4f};{min(kt_land+0.07, 0.99):.4f};1" dur="{DUR}s" repeatCount="indefinite"/>'
            f'<rect x="{tx-10}" y="{ty-6}" width="4" height="4" fill="#38bdf8"/>'
            f'<rect x="{tx+7}" y="{ty-6}" width="4" height="4" fill="#fde047"/>'
            f'<rect x="{tx-2}" y="{ty-12}" width="4" height="4" fill="#f43f5e"/>'
            f'</g>'
        )

        week_hit_pct[w_idx] = t_land
        prev_sx, prev_sy = sx, sy

    hero_kf.append("95%, 100% { transform: translate(16px, 100px); }")

    cells_svg = []
    col_keyframes = []
    for w_idx, week in enumerate(weeks):
        x = gx0 + w_idx * step
        hit = round(start_pct + (w_idx / max(num_weeks - 1, 1)) * (end_pct - start_pct), 2)
        if w_idx in week_hit_pct:
            hit = round(week_hit_pct[w_idx], 2)
        col_keyframes.append(
            f".c_w{w_idx}{{animation:eat_{w_idx} {DUR}s steps(1,end) infinite;}}"
            f"@keyframes eat_{w_idx}{{0%,{hit:.2f}%{{opacity:1;}} {hit+0.01:.2f}%,95%{{opacity:0.18;}} 95.01%,100%{{opacity:1;}}}}"
        )
        for d_idx, day in enumerate(week["contributionDays"]):
            y = gy0 + d_idx * step
            col = LEVEL_COLORS.get(day["contributionLevel"], "#161b22")
            if day["contributionCount"] > 0:
                cells_svg.append(
                    f'<rect class="c_w{w_idx}" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{col}"/>'
                )
            else:
                cells_svg.append(
                    f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{col}"/>'
                )

    hero_art = build_hero_svg(hero_cfg, px_size=2)
    bg_rect = '<rect x="0" y="0" width="900" height="150" rx="12" fill="#090d16"/>' if THEME == "dark" else ""

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 150" width="900" height="150" role="img" aria-label="16-bit {HERO_NAME} contribution sweep for {USERNAME}">
  <style>
    .hero-hop {{
      animation: heroHop {DUR}s linear infinite;
    }}
    @keyframes heroHop {{
      {chr(10).join("      " + k for k in hero_kf)}
    }}
    .sense-flash {{
      animation: senseFl {DUR}s steps(1, end) infinite;
    }}
    @keyframes senseFl {{
      0%, 3% {{ opacity: 0; }}
      3.5%, 6.5%, 9.0% {{ opacity: 1; }}
      5.0%, 7.8%, 10.2%, 100% {{ opacity: 0; }}
    }}
    {"".join(col_keyframes)}
  </style>

  <g shape-rendering="crispEdges">
    {bg_rect}
    <g>{"".join(cells_svg)}</g>
    <g>{"".join(web_lines_svg)}</g>
    <g>{"".join(spark_svg)}</g>
    <g class="hero-hop">
      <g class="sense-flash" opacity="0" stroke="{hero_cfg["sense"]}" stroke-width="1.8" fill="none">
        <polyline points="2,-4 -3,-8 2,-12"/>
        <polyline points="30,-4 35,-8 30,-12"/>
      </g>
      {hero_art}
    </g>
  </g>
</svg>
'''

    out_dir = os.path.dirname(OUT_PATH)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(svg)
    ET.parse(OUT_PATH)
    print(f"Generated {OUT_PATH} (hero={HERO_NAME}, theme={THEME}, speed={SPEED})")

if __name__ == "__main__":
    main()
