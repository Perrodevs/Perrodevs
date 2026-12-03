"""Read public repository metadata and build a visibility-filtered calendar."""
import json
import os
import time
from datetime import date, timedelta
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

USER = "Perrodevs"
API = "https://api.github.com"

QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      totalRepositoriesWithContributedCommits
      commits: commitContributionsByRepository(maxRepositories: 100) {
        repository { visibility }
        contributions(first: 100) {
          pageInfo { hasNextPage }
          nodes { occurredAt isRestricted commitCount }
        }
      }
      issues: issueContributions(first: 100) {
        pageInfo { hasNextPage }
        nodes { occurredAt isRestricted issue { repository { visibility } } }
      }
      pulls: pullRequestContributions(first: 100) {
        pageInfo { hasNextPage }
        nodes { occurredAt isRestricted pullRequest { repository { visibility } } }
      }
      reviews: pullRequestReviewContributions(first: 100) {
        pageInfo { hasNextPage }
        nodes { occurredAt isRestricted pullRequestReview { repository { visibility } } }
      }
      repos: repositoryContributions(first: 100) {
        pageInfo { hasNextPage }
        nodes { occurredAt isRestricted repository { visibility } }
      }
    }
  }
}
"""


def request(path, payload=None):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "PolloDEV-profile"}
    if token := os.environ.get("GH_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps(payload).encode() if payload else None
    if body:
        headers["Content-Type"] = "application/json"
    req = Request(API + path, data=body, headers=headers)
    for attempt in range(3):
        try:
            with urlopen(req, timeout=20) as response:
                return json.load(response)
        except URLError as error:
            if attempt == 2 or isinstance(error, HTTPError) and error.code < 500:
                raise
            time.sleep(1 + attempt)


def public_repos():
    page = 1
    while True:
        rows = request(f"/users/{USER}/repos?type=owner&per_page=100&page={page}")
        yield from (repo for repo in rows if repo["private"] is False)
        if len(rows) < 100:
            return
        page += 1


def contribution_days(start: date, end: date):
    result = request("/graphql", {"query": QUERY, "variables": {
        "login": USER, "from": f"{start}T00:00:00Z", "to": f"{end}T23:59:59Z",
    }})
    if result.get("errors"):
        raise ValueError("GitHub GraphQL could not return a complete public contribution view")
    collection = result["data"]["user"]["contributionsCollection"]
    commits = collection["commits"]
    groups = [row["contributions"] for row in commits]
    groups += [collection[key] for key in ("issues", "pulls", "reviews", "repos")]
    if len(commits) != collection["totalRepositoriesWithContributedCommits"] or any(
        group["pageInfo"]["hasNextPage"] for group in groups
    ):
        if start == end:
            raise ValueError("GitHub truncated a single contribution day")
        midpoint = start + (end - start) // 2
        return contribution_days(start, midpoint) | contribution_days(midpoint + timedelta(days=1), end)

    days = {start + timedelta(days=offset): 0 for offset in range((end - start).days + 1)}

    def add(node, repository, count):
        occurred = date.fromisoformat(node["occurredAt"][:10])
        if repository and repository["visibility"] == "PUBLIC" and occurred in days:
            days[occurred] += count

    for group in commits:
        for node in group["contributions"]["nodes"]:
            if not node["isRestricted"]:
                add(node, group["repository"], node["commitCount"])
    for key, source in (("issues", "issue"), ("pulls", "pullRequest"),
                        ("reviews", "pullRequestReview"), ("repos", None)):
        for node in collection[key]["nodes"]:
            if node["isRestricted"]:
                continue
            repository = (node[source] or {}).get("repository") if source else node["repository"]
            add(node, repository, 1)
    return days
