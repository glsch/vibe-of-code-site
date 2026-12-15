import re
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
CONFIG = yaml.safe_load((ROOT / "mkdocs.yml").read_text(encoding="utf-8"))
FIGURE = re.compile(r"<figure[^>]*>(.*?)</figure>", re.DOTALL)
IMAGE = re.compile(r'!\[([^\]]+)\]\(([^)]+)\)\{ width="\d+" height="\d+" \}')
LOGO = ROOT / "theme" / "logo"
PATH = re.compile(r'<path[^>]* d="([^"]+)"')


class FiguresTest(unittest.TestCase):
    def test_every_figure_has_its_image_and_its_size(self):
        shown = 0
        for page in sorted(DOCS.glob("*.md")):
            for figure in FIGURE.findall(page.read_text(encoding="utf-8")):
                with self.subTest(page=page.name):
                    image = IMAGE.search(figure)
                    self.assertIsNotNone(image, "an image with its alt text, width and height")
                    self.assertTrue((DOCS / image.group(2)).is_file(), image.group(2))
                    shown += 1
        self.assertEqual(shown, 3)

    def test_only_the_photo_has_a_caption(self):
        for page in sorted(DOCS.glob("*.md")):
            for figure in FIGURE.findall(page.read_text(encoding="utf-8")):
                with self.subTest(page=page.name):
                    if ".gif)" in figure:
                        self.assertNotIn("<figcaption>", figure)
                    else:
                        self.assertIn("gallica.bnf.fr", figure)

    def test_every_image_in_the_folder_is_shown(self):
        pages = "".join(page.read_text(encoding="utf-8") for page in DOCS.glob("*.md"))
        for image in (DOCS / "assets" / "images").iterdir():
            with self.subTest(image=image.name):
                self.assertIn(f"assets/images/{image.name}", pages)


class DataPageTest(unittest.TestCase):
    def test_data_right_after_the_task(self):
        pages = [next(iter(item.values())) for item in CONFIG["nav"]]
        self.assertEqual(pages[:2], ["index.md", "data.md"])

    def test_until_it_opens_the_data_page_is_a_countdown(self):
        page = (DOCS / "data.md").read_text(encoding="utf-8")
        self.assertIn('<div class="countdown" data-done="', page)
        self.assertLess(len(page), 600)

    def test_the_countdown_and_the_workflow_agree_on_the_time(self):
        workflow = (ROOT / ".github" / "workflows" / "publish.yml").read_text(encoding="utf-8")
        reveal_at = re.search(r'REVEAL_AT: "([^"]+)"', workflow).group(1)
        self.assertEqual(CONFIG["extra"]["data_opens"], reveal_at)

    def test_the_workflow_ignores_the_time_only_for_a_rehearsal_or_when_asked_to_publish_now(self):
        workflow = (ROOT / ".github" / "workflows" / "publish.yml").read_text(encoding="utf-8")
        lines = [line.strip() for line in workflow.splitlines() if "--ignore-time" in line]
        self.assertEqual(
            lines,
            [
                'if [ "$REHEARSAL" = true ]; then options="--ignore-time --require"; fi',
                'if [ "$PUBLISH_DATA_NOW" = yes ]; then options="--ignore-time --require"; fi',
            ],
        )
        self.assertIn(
            "PUBLISH_DATA_NOW: ${{ github.event_name == 'workflow_dispatch' && inputs.publish_data_now || '' }}",
            workflow,
        )

    def test_the_workflow_runs_only_on_a_push_or_by_hand(self):
        workflow = (ROOT / ".github" / "workflows" / "publish.yml").read_text(encoding="utf-8")
        self.assertNotIn("schedule:", workflow)

    def test_the_pages_ask_for_no_password_to_get_the_data(self):
        lines = [
            f"{page.name}: {line.strip()}"
            for page in sorted(DOCS.glob("*.md"))
            for line in page.read_text(encoding="utf-8").splitlines()
            if "password" in line.lower() and "link" in line.lower()
        ]
        self.assertEqual(lines, [])


class LogoTest(unittest.TestCase):
    def test_every_animation_is_there_with_its_duration(self):
        animations = CONFIG["extra"]["logo_animations"]
        self.assertEqual(len(animations), len(set(animations)))
        for name in animations:
            with self.subTest(animation=name):
                svg = (LOGO / f"{name}.svg").read_text(encoding="utf-8")
                self.assertRegex(svg, rf'data-emoji="{name}" data-duration="[\d.]+"')

    def test_every_animation_starts_and_ends_on_the_logo(self):
        face = PATH.findall((LOGO / "face.svg").read_text(encoding="utf-8"))
        self.assertTrue(face)
        for name in CONFIG["extra"]["logo_animations"]:
            with self.subTest(animation=name):
                svg = (LOGO / f"{name}.svg").read_text(encoding="utf-8")
                rest = re.search(rf'<g id="{name}-rest">(.*?)</g>', svg, re.DOTALL).group(1)
                self.assertEqual(PATH.findall(rest), face)

    def test_the_logo_is_drawn_inline_as_its_animations_are(self):
        template = (ROOT / "theme" / "main.html").read_text(encoding="utf-8")
        self.assertIn('{% include "logo/face.svg" %}', template)
        self.assertNotIn("<img", template)
        self.assertTrue((LOGO / "face.svg").read_text(encoding="utf-8").startswith("<svg "))

    def test_the_masthead_is_the_same_on_every_page(self):
        template = (ROOT / "theme" / "main.html").read_text(encoding="utf-8")
        body = re.search(r"<body[^>]*>", template).group(0)
        masthead = re.search(r'<header class="masthead">.*?</header>', template, re.DOTALL).group(0)
        self.assertNotIn("page", body + masthead)
        self.assertNotIn(".home", (ROOT / "theme" / "css" / "site.css").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
