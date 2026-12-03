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
            static = ElementTree.fromstring(still_svg(hero(palette)))
            self.assertFalse(static.findall(".//svg:animate", ns))

    def test_typing_reveals_whole_glyphs(self):
        ns = {"svg": "http://www.w3.org/2000/svg"}
        phrases = ("Software developer", "Building local AI systems", "Game developer", "Creating developer tools")
        for palette in THEMES.values():
            markup = intro(palette)
            root = ElementTree.fromstring(markup)
            lines = root.findall(".//svg:text[@class='motion']", ns)
            self.assertEqual(len(lines), len(phrases))
            for line, phrase in zip(lines, phrases):
                glyphs = line.findall("./svg:tspan", ns)
                self.assertEqual([glyph.text for glyph in glyphs], list(phrase))
                for glyph in glyphs:
                    animation = glyph.find("./svg:animate", ns)
                    self.assertEqual(animation.get("attributeName"), "opacity")
                    self.assertEqual(animation.get("calcMode"), "discrete")
            static = ElementTree.fromstring(still_svg(markup))
            self.assertFalse(static.findall(".//svg:animate", ns))
            self.assertIn(phrases[0], "".join(static.itertext()))


if __name__ == "__main__":
    unittest.main()
