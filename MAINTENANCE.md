# PolloDEV profile maintenance

## Record a challenge release

Add a record to `data/challenge.json` when a project assigned to this challenge has a public release. Use its assigned day, name, public GitHub release URL, and publication date. Omitted days remain pending. DevPulse is currently the only completed project.

```bash
python3 scripts/profile.py --local
python3 -m unittest discover -s scripts -p 'test_*.py'
```

Commit the updated JSON, README summary, and both dashboard SVGs. The script also regenerates the original illustrations from `scripts/art.py` and the featured card definitions in `scripts/profile.py`. Keep the public links and alternative text in the README in sync with project changes.

## Refresh GitHub data

`GH_TOKEN="$(gh auth token)" python3 scripts/profile.py` fetches current data using an existing GitHub CLI session. The workflow uses its own built-in token. It checks preview branches with read access and only pushes graphics from the default branch. On that branch, **Actions → Profile graphics → Run workflow** triggers a manual refresh. The scheduled run is daily. Generated commits use the built-in token and do not trigger another push run.

Repository counts and stars cover original repositories currently public and owned by the account. Languages show the primary language by repository count. The animated calendar uses the past 26 calendar columns in UTC. It includes commits, issues, pull requests, reviews, and repository creation when GitHub returns them with explicit public visibility. Restricted records are skipped. If GraphQL is unavailable to the workflow token, the card is explicitly titled *Public activity events* and uses the available subset from GitHub's public event feed. Neither view republishes private counts or repository names.

## Rendering

GitHub reads the SVGs as images through `picture` theme variants. The banner, typing line, snake, and footer use native SVG animation and include reduced-motion alternatives. Theme selection can follow the browser color preference. Older or motion-disabled viewers get static content. Generated values and link destinations are also represented in accessible text where they are needed to use the profile.

## References checked for the redesign

[Platane](https://github.com/Platane) demonstrates animated contribution art. [DenverCoder1](https://github.com/DenverCoder1) demonstrates a compact animated introduction. [Sindre Sorhus](https://github.com/sindresorhus) keeps the initial navigation focused on projects.

The eight upstream repositories were reachable and unarchived when reviewed. GitHub reported MIT for [Readme Stats](https://github.com/anuraghazra/github-readme-stats), [Streak Stats](https://github.com/DenverCoder1/github-readme-streak-stats), [Typing SVG](https://github.com/DenverCoder1/readme-typing-svg), [Skill Icons](https://github.com/tandpfun/skill-icons), [Profile Summary Cards](https://github.com/vn7n24fzkq/github-profile-summary-cards), [Activity Graph](https://github.com/Ashutosh00710/github-readme-activity-graph), and [Capsule Render](https://github.com/kyechan99/capsule-render). The latest recorded pushes ranged from February through December 2026. [Platane/snk](https://github.com/Platane/snk) had a November 2026 push and no license file surfaced at the root or via the license API. These projects informed the layout and SVG delivery approach. The profile generates its own artwork and loads no hosted SVG endpoints from those projects.
