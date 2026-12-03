import unittest
from datetime import date
from unittest.mock import patch
from xml.etree import ElementTree

from art import THEMES, hero, intro, still_svg
from github_data import contribution_days
from profile import challenge, challenge_data, weekly_snake

EMPTY = {"pageInfo": {"hasNextPage": False}, "nodes": []}
TODAY = date(2026, 12, 2)


class ProfileTest(unittest.TestCase):
    def test_calendar_uses_only_explicitly_public_contributions(self):
        def node(count, restricted=False):
            return {"occurredAt": "2026-12-02T01:00:00Z", "commitCount": count, "isRestricted": restricted}

        commits = [
            {"repository": {"visibility": "PUBLIC"}, "contributions": dict(EMPTY, nodes=[node(3), node(20, True)])},
            {"repository": {"visibility": "PRIVATE"}, "contributions": dict(EMPTY, nodes=[node(99)])},
            {"repository": {"visibility": "INTERNAL"}, "contributions": dict(EMPTY, nodes=[node(999)])},
        ]
        collection = dict(totalRepositoriesWithContributedCommits=3, commits=commits,
                          issues=EMPTY, pulls=EMPTY, reviews=EMPTY, repos=EMPTY)
        with patch("github_data.request", return_value={"data": {"user": {"contributionsCollection": collection}}}):
            self.assertEqual(contribution_days(TODAY, TODAY), {TODAY: 3})

    def test_graphics_parse(self):
        ns = {"svg": "http://www.w3.org/2000/svg"}
        total, projects, latest = challenge_data()
        for palette in THEMES.values():
            dashboard = ElementTree.fromstring(challenge(palette, total, projects, latest))
            self.assertEqual(len(dashboard.findall(".//svg:g/svg:title", ns)), total)
            calendar = ElementTree.fromstring(weekly_snake(palette, {TODAY: 3}, TODAY, TODAY, "Public contributions"))
            self.assertIsNotNone(calendar.find(".//svg:animateMotion", ns))
            typing = ElementTree.fromstring(intro(palette))
            self.assertEqual(len(typing.findall(".//svg:clipPath/svg:rect/svg:animate", ns)), 4)
            static = ElementTree.fromstring(still_svg(hero(palette)))
            self.assertFalse(static.findall(".//svg:animate", ns))


if __name__ == "__main__":
    unittest.main()
