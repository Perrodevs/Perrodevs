"""Original SVG components for the PolloDEV profile."""
from html import escape
from xml.etree import ElementTree

WIDTH = 720
THEMES = {
    "dark": dict(bg="#101118", panel="#191b29", edge="#353953", grid="#282b3e",
                 ink="#f1effa", muted="#b8bfd6", violet="#c8afff", blue="#9abaff", glow="#302452"),
    "light": dict(bg="#f7f5ff", panel="#eeebfc", edge="#cbc3e2", grid="#e7e0f4",
                  ink="#211a35", muted="#514765", violet="#6741b3", blue="#2358a0", glow="#e2d3ff"),
}
MONO = "ui-monospace,SFMono-Regular,Consolas,monospace"
SANS = "system-ui,-apple-system,sans-serif"
ICONS = {
    "code": "M10 8 4 16l6 8m12-16 6 8-6 8m-3-19-6 22",
    "pulse": "M3 17h6l4-9 5 16 4-7h7",
    "loop": "M16 16c-4-8-12-8-12 0s8 8 12 0 12-8 12 0-8 8-12 0Z",
    "chess": "M9 25h16v4H7v-4h2l2-7 4-5-5 2-4-3 8-9 2 4c7-1 9 5 9 10v8",
    "brain": "M16 7v18M8 14H4m24 0h-4M8 9l8-5 8 5v13l-8 6-8-6Zm0 9 8 4 8-4",
    "ui": "M4 6h24v20H4Zm0 5h24M12 11v15m4-10h8m-8 5h8",
    "data": "M7 9c0-5 18-5 18 0s-18 5-18 0v13c0 5 18 5 18 0V9M7 15c0 5 18 5 18 0",
    "desktop": "M4 6h24v16H4Zm8 21h8m-4-5v5",
    "tool": "M6 8l9 8-9 8m12 0h8",
}


def label(x, y, value, size, color, *, font=MONO, weight=500, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')


def icon(name, x, y, size, color):
    return (f'<path d="{ICONS[name]}" transform="translate({x} {y}) scale({size / 32})" '
            f'fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')


def rect(x, y, w, h, radius, fill, stroke="none"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>'


def svg(title, height, p, content, *, width=WIDTH, extra="", background=None):
    definitions = f'''
  <linearGradient id="accent"><stop stop-color="{p['violet']}"/><stop offset="1" stop-color="{p['blue']}"/></linearGradient>
  <radialGradient id="halo"><stop stop-color="{p['glow']}"/><stop offset="1" stop-color="{p['glow']}" stop-opacity="0"/></radialGradient>
  <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="{p['grid']}"/></pattern>
  <clipPath id="panel"><rect x="1" y="1" width="{width-2}" height="{height-2}" rx="17"/></clipPath>
{extra}
'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">
<title id="title">{escape(title)}</title>
<defs>{definitions}</defs>
<style>
  .motion {{ display: inline }}
  .still {{ display: none }}
  @media (prefers-reduced-motion: reduce) {{
    .motion {{ display: none }}
    .still {{ display: inline }}
  }}
</style>
{rect(1, 1, width-2, height-2, 17, background or p['bg'], p['edge'])}
<g clip-path="url(#panel)">
{content}
</g>
</svg>
'''


def still_svg(markup):
    namespace = "http://www.w3.org/2000/svg"
    ElementTree.register_namespace("", namespace)
    root = ElementTree.fromstring(markup)
    for parent in root.iter():
        for child in list(parent):
            if child.get("class") == "motion" or child.tag == f"{{{namespace}}}style":
                parent.remove(child)
            elif child.get("class") == "still":
                del child.attrib["class"]
    return ElementTree.tostring(root, encoding="unicode") + "\n"


def hero(p):
    circuits = ["M432 0V41L480 89H544L582 127H720", "M530 0V42L573 85H625L660 120V234",
                "M691 0V55L641 105V173L608 206V248", "M414 247V207L453 168H501L531 138H720"]
    traces = []
    for i, path in enumerate(circuits):
        duration = 5 + i
        traces.append(f'''<path d="{path}" stroke="{p['edge']}" fill="none" stroke-width="1.4"/>
<path class="motion" d="{path}" stroke="url(#accent)" fill="none" stroke-width="2" pathLength="100" stroke-dasharray="10 90" opacity=".72">
  <animate attributeName="stroke-dashoffset" from="100" to="0" begin="{i * 0.7}s" dur="{duration}s" repeatCount="indefinite"/>
</path>''')
    particles = "".join(
        f'<circle class="motion" cx="{x}" cy="{y}" r="{r}" fill="{p["violet"]}" opacity=".35">'
        f'<animate attributeName="opacity" values=".28;.75;.28" dur="{4+i}s" repeatCount="indefinite"/></circle>'
        for i, (x, y, r) in enumerate([(480, 89, 3), (531, 138, 2), (625, 85, 3), (641, 173, 2), (453, 168, 2)])
    )
    return svg("PolloDEV. Build, experiment, ship.", 240, p, f'''
<ellipse cx="550" cy="114" rx="341" ry="206" fill="url(#halo)"/>
{rect(1, 1, 718, 238, 17, "url(#grid)")}
{''.join(traces)}
{particles}
{rect(36, 36, 59, 52, 12, p['panel'], p['edge'])}
{icon('code', 49, 46, 33, p['violet'])}
<path d="M108 62H178" stroke="{p['edge']}"/><circle cx="183" cy="62" r="3" fill="{p['blue']}"/>
<text x="35" y="158" font-family="{SANS}" font-size="98" font-weight="800" letter-spacing="-6" fill="{p['ink']}">Pollo<tspan fill="url(#accent)">DEV</tspan></text>
{label(40, 201, "BUILD  ·  EXPERIMENT  ·  SHIP", 21, p['muted'], weight=650)}
''')


def intro(p):
    phrases = ["Software developer", "Building local AI systems", "Game developer", "Creating developer tools"]
    lines = []
    phrase_duration = 5
    typing_interval = 0.08
    duration = len(phrases) * phrase_duration
    for index, phrase in enumerate(phrases):
        end = (index + 1) * phrase_duration / duration
        glyphs = []
        for position, character in enumerate(phrase, start=1):
            start = (index * phrase_duration + position * typing_interval) / duration
            # Leave glyph sizing to the browser and reveal each glyph atomically.
            values, times = ("0;1;0;0", f"0;{start:.4f};{end:.4f};1") if end < 1 else (
                "0;1;1", f"0;{start:.4f};1"
            )
            glyphs.append(
                f'<tspan opacity="{int(index == 0)}">{escape(character)}'
                f'<animate attributeName="opacity" values="{values}" keyTimes="{times}" '
                f'calcMode="discrete" dur="{duration}s" repeatCount="indefinite"/></tspan>'
            )
        lines.append(
            f'<text class="motion" x="70" y="42" font-family="{MONO}" font-size="22" '
            f'fill="{p["ink"]}" font-weight="650" xml:space="preserve">{"".join(glyphs)}</text>'
        )
    return svg("Software developer building local AI systems, games and tools.", 64, p, f'''
{label(25, 42, "›_", 25, p['violet'], weight=700)}
{''.join(lines)}
<g class="still">{label(70, 42, phrases[0], 22, p['ink'], weight=650)}</g>
<circle class="motion" cx="684" cy="34" r="4" fill="{p['blue']}">
<animate attributeName="opacity" values=".25;.9;.25" dur="3.2s" repeatCount="indefinite"/></circle>
''')


def project(p, name, glyph, line, stack, status):
    return svg(name, 147, p, f'''
<ellipse cx="345" cy="43" rx="139" ry="114" fill="url(#halo)"/>
<path d="M295 1v18l30 30h55m-62-48v14l31 31v42l22 22h9" fill="none" stroke="{p['edge']}"/>
{rect(17, 17, 38, 38, 8, p['panel'], p['edge'])}
{icon(glyph, 24, 24, 24, p['violet'])}
{label(66, 43, name, 25, p['ink'], font=SANS, weight=760)}
{label(18, 79, line, 16, p['muted'], font=SANS)}
{label(18, 106, stack, 14, p['ink'])}
<circle cx="23" cy="125" r="3.5" fill="{p['blue']}"/>
{label(34, 130, status, 13, p['violet'], weight=700)}
''', width=380)


def stack(p):
    groups = [
        ("code", "Languages", "Rust · TypeScript · Python · C++17 · Luau"),
        ("ui", "Frontend", "React · Vite · CSS"),
        ("data", "Backend & data", "SQLite · Rust services"),
        ("brain", "AI & local models", "LM Studio · Ollama"),
        ("desktop", "Desktop development", "Tauri · macOS Apple Silicon"),
        ("chess", "Game development", "devkitARM · libctru · Roblox"),
        ("tool", "Developer tools", "Git · GitHub Actions"),
    ]
    items = []
    for i, (glyph, category, tools) in enumerate(groups):
        y = 12 + i * 59
        items += [rect(12, y, 456, 52, 8, p["panel"]), icon(glyph, 23, y+12, 25, p["violet"]),
                  label(58, y+21, category, 16, p["ink"], font=SANS, weight=750),
                  label(58, y+42, tools, 17, p["muted"], font=SANS)]
    return svg("Technologies grouped by discipline.", 431, p, ''.join(items), width=480)


def footer(p):
    return svg("From ideas to real software.", 77, p, f'''
<path d="M0 38h75l20-20h70m390 40h65l20-20h80" fill="none" stroke="{p['edge']}"/>
<g class="motion" fill="url(#accent)">
  <circle r="3.5"><animateMotion path="M2 38H75L95 18H165" dur="6s" repeatCount="indefinite"/></circle>
  <circle r="3.5"><animateMotion path="M555 58H620L640 38H718" dur="6s" repeatCount="indefinite"/></circle>
</g>
{label(360, 46, "From ideas to real software.", 24, p['ink'], anchor="middle")}
''')
