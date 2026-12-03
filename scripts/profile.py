"""Build GitHub-safe SVGs and the accessible challenge summary."""
import argparse
import json
import re
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlparse

from art import MONO, SANS, THEMES, footer, hero, intro, label, project, rect, stack, still_svg, svg
from github_data import contribution_days, public_repos, request

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = {
    "devpulse": ("DevPulse", "pulse", "GitHub analytics & hybrid AI insights", "Rust · Tauri · React · TypeScript", "PUBLIC BETA · MIT"),
    "continuum": ("Continuum", "loop", "Local AI workspace for Apple Silicon", "Rust · Tauri · React · SQLite", "V1.0.0 · BUILD FROM SOURCE"),
    "chess": ("3DS Chess", "chess", "Dual-screen chess with offline rivals", "C++17 · devkitARM · libctru", "1.4.0 RC2 · HARDWARE TESTING PENDING"),
    "macbrain": ("MacBrain", "brain", "Local AI agent with persistent memory", "Python · SQLite · LM Studio", "V0.4 · DOCUMENTED SOURCE"),
}


def write(path, content):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def challenge_data():
    data = json.loads((ROOT / "data/challenge.json").read_text())
    total = data["total"]
    if total != 30:
        raise ValueError("The challenge must contain 30 days")
    projects = {}
    for item in data["projects"]:
        day = item["day"]
        url = urlparse(item["release"])
        date.fromisoformat(item["published"])
        if type(day) is not int or not 1 <= day <= total or day in projects:
            raise ValueError("Every completed day must be unique and from 1 to 30")
        if not re.fullmatch(r"[\w .+&-]{1,28}", item["name"]) or not (
            url.scheme == "https" and url.netloc == "github.com"
            and re.fullmatch(r"/[\w.-]+/[\w.-]+/releases/tag/[\w.-]+", url.path)
            and not (url.query or url.fragment)
        ):
            raise ValueError("Every project needs a name and a GitHub release link")
        projects[day] = item
    latest = max(projects.values(), key=lambda item: (item["published"], item["day"]), default=None)
    return total, projects, latest


def challenge(p, total, projects, latest):
    percent = len(projects) * 100 / total
    cells = []
    for i in range(total):
        x = 29 + (i % 10) * 67
        y = 142 + (i // 10) * 54
        item = projects.get(i+1)
        name = item["name"] if item else "Pending"
        color = p["violet"] if item else p["muted"]
        cells.append(f'<g><title>Day {i+1:02d} — {name.replace("&", "&amp;")}</title>'
                     + rect(x, y, 56, 42, 8, p["panel"], color if item else p["edge"])
                     + label(x+28, y+28, f"{i+1:02d}", 22, color, anchor="middle", weight=650) + "</g>")
    latest_name = f"Day {latest['day']:02d} · {latest['name']}" if latest else "Awaiting first release"
    bar = rect(28, 105, 664 * percent / 100, 8, 4, "url(#accent)") if percent else ""
    return svg(f"{len(projects)} of {total} projects completed. Latest: {latest_name}.", 380, p, f'''
{label(28, 38, "30 DAYS / 30 PROJECTS", 22, p['violet'], weight=750)}
{label(28, 87, f"{len(projects):02d} / {total} completed", 31, p['ink'], font=SANS, weight=750)}
{label(692, 86, f"{percent:.1f}%", 27, p['blue'], anchor="end", weight=700)}
{rect(28, 105, 664, 8, 4, p['edge'])}{bar}
{''.join(cells)}
<path d="M29 308H691" stroke="{p['edge']}"/>
{label(29, 334, "LATEST RELEASE", 17, p['muted'])}
{label(29, 360, latest_name, 23, p['ink'], font=SANS, weight=700)}
{label(690, 334, f"{total-len(projects)} pending", 18, p['muted'], anchor="end")}
''')


def update_summary(total, projects):
    path = ROOT / "README.md"
    template = path.read_text()
    summary = f"**{len(projects)} of {total} complete** · {total - len(projects)} pending"
    links = [f"- Day {day:02d} · [{item['name']}]({item['release']})" for day, item in sorted(projects.items())]
    if links:
        summary += "\n\n" + "\n".join(links)
    start = "<!-- challenge:start -->"
    end = "<!-- challenge:end -->"
    before, _, tail = template.partition(start)
    _, closing, after = tail.partition(end)
    if not closing:
        raise ValueError("README is missing its challenge markers")
    path.write_text(f"{before}{start}\n{summary}\n{end}{after}", encoding="utf-8")


def read_activity(start, end):
    try:
        return contribution_days(start, end), "Public contributions"
    except (ValueError, HTTPError, KeyError, TypeError) as error:
        # The repository-scoped token can lack GraphQL contribution access.
        # This alternate source is separately labeled and never includes private events.
        print(f"Contribution calendar unavailable ({type(error).__name__}); reading public activity events.")
        days = Counter()
        seen = set()
        types = {"PushEvent", "PullRequestEvent", "PullRequestReviewEvent", "IssuesEvent", "CreateEvent", "ForkEvent"}
        for page in range(1, 4):
            rows = request(f"/users/Perrodevs/events/public?per_page=100&page={page}")
            for event in rows:
                day = date.fromisoformat(event["created_at"][:10])
                if event["public"] is True and event["type"] in types and start <= day <= end and event["id"] not in seen:
                    days[day] += 1
                    seen.add(event["id"])
            if len(rows) < 100:
                break
        return days, "Public activity events"


def weekly_snake(p, days, first, last, source):
    columns = 26
    levels = [p["panel"], p["edge"], p["glow"], p["violet"], p["blue"]]
    cells, points = [], []
    for col in range(columns):
        for row in range(7):
            current = first + timedelta(days=col*7+row)
            x, y = 29+col*26, 79+row*22
            count = days.get(current, 0)
            level = min(4, count.bit_length())
            detail = f"{count} recorded" if current <= last else "future date"
            cells.append(f'<g><title>{current} · {detail}</title>{rect(x, y, 18, 17, 3, levels[level])}</g>')
        for row in (range(7) if col % 2 == 0 else range(6, -1, -1)):
            current = first + timedelta(days=col*7+row)
            if current <= last:
                points.append(f"{38+col*26},{87.5+row*22}")
    path = "M" + " L".join(points)
    trail = f'''<g class="motion">
<path d="{path}" pathLength="100" fill="none" stroke="{p['blue']}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="2 98" opacity=".79">
<animate attributeName="stroke-dashoffset" from="2" to="-100" dur="24s" repeatCount="indefinite"/></path>
<circle r="5" fill="{p['violet']}"><animateMotion path="{path}" dur="23.53s" calcMode="paced" repeatCount="indefinite"/></circle>
</g>'''
    total = sum(days.values())
    active = sum(count > 0 for count in days.values())
    return svg(f"{source}: {total} recorded on {active} days.", 283, p, f'''
{label(28, 40, source, 27, p['ink'], font=SANS, weight=750)}
{label(692, 38, f"{total} recorded · {active} active days", 18, p['violet'], anchor="end")}
{''.join(cells)}
{trail}
{label(29, 254, first.isoformat(), 19, p['muted'])}
{label(691, 254, last.isoformat(), 19, p['muted'], anchor="end")}
''')


def stats(p, repos):
    stars = sum(repo["stargazers_count"] for repo in repos)
    languages = Counter(repo["language"] for repo in repos if repo["language"])
    labels = sorted(languages.items(), key=lambda item: (-item[1], item[0]))[:4]
    items = [
        rect(22, 62, 192, 121, 12, p["panel"], p["edge"]),
        label(40, 120, len(repos), 47, p["violet"], font=SANS, weight=800),
        label(40, 155, "Public repos", 19, p["muted"]),
        rect(225, 62, 192, 121, 12, p["panel"], p["edge"]),
        label(244, 120, stars, 47, p["blue"], font=SANS, weight=800),
        label(244, 155, "Stars received", 19, p["muted"]),
        label(447, 80, "Primary languages", 22, p["ink"], font=SANS, weight=700),
    ]
    for index, (name, count) in enumerate(labels):
        y = 111 + 26 * index
        items += [label(447, y, name, 19, p["muted"]),
                  rect(584, y-9, 74 * count / labels[0][1], 7, 3, "url(#accent)"),
                  label(690, y, count, 18, p["muted"], anchor="end")]
    return svg(f"{len(repos)} original public repositories with {stars} stars received.", 219, p,
               label(22, 41, "Public repositories", 29, p["ink"], font=SANS, weight=750) + "".join(items))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", action="store_true", help="Generate art and challenge assets without GitHub API calls")
    args = parser.parse_args()
    total, projects, latest = challenge_data()
    update_summary(total, projects)
    if not args.local:
        last = datetime.now(timezone.utc).date()
        first = last - timedelta(days=(last.weekday()+1) % 7 + 25*7)
        repos = [repo for repo in public_repos() if not repo["fork"]]
        days, source = read_activity(first, last)
        print(f"{len(repos)} original public repositories, {sum(r['stargazers_count'] for r in repos)} stars, {sum(days.values())} {source.lower()}.")
    for theme, colors in THEMES.items():
        outputs = {
            "banners/hero": hero(colors), "banners/typing": intro(colors), "banners/footer": footer(colors),
            "branding/stack": stack(colors), "challenge/progress": challenge(colors, total, projects, latest),
        }
        for key, content in PROJECTS.items():
            outputs[f"projects/{key}"] = project(colors, *content)
        if not args.local:
            outputs.update({
                "stats/repositories": stats(colors, repos),
                "animations/contribution-snake": weekly_snake(colors, days, first, last, source),
            })
        for name, content in outputs.items():
            write(f"assets/{name}-{theme}.svg", content)
            if name.startswith(("banners/", "animations/")):
                write(f"assets/{name}-static-{theme}.svg", still_svg(content))


if __name__ == "__main__":
    main()
