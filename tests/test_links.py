"""Every relative link in the markdown resolves, and so does its #anchor."""

import os
import re
import unittest

from helpers import REPO_ROOT, files_under

LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
HEADING_RE = re.compile(r"^#{1,6} (.+?)\s*$", re.M)
FENCE_RE = re.compile(r"^```.*?^```", re.M | re.S)
CODE_SPAN_RE = re.compile(r"`[^`\n]*`")


def anchor(heading):
    """A heading's anchor as GitHub makes it: lower case, punctuation dropped, spaces to hyphens."""
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")


def anchors(path):
    with open(path, encoding="utf-8") as f:
        text = FENCE_RE.sub("", f.read())
    return {anchor(h) for h in HEADING_RE.findall(text)}


def markdown_files():
    return [p for p in files_under(REPO_ROOT, ".md") if f"{os.sep}.git{os.sep}" not in p]


class LinksTest(unittest.TestCase):
    def test_relative_links_resolve(self):
        for path in markdown_files():
            with open(path, encoding="utf-8") as f:
                text = CODE_SPAN_RE.sub("", FENCE_RE.sub("", f.read()))
            for link in LINK_RE.findall(text):
                if re.match(r"[a-z]+:", link):
                    continue
                target, _, fragment = link.partition("#")
                resolved = os.path.normpath(os.path.join(os.path.dirname(path), target)) if target else path
                with self.subTest(file=os.path.relpath(path, REPO_ROOT), link=link):
                    self.assertTrue(os.path.exists(resolved), "no such file")
                    if fragment and resolved.endswith(".md"):
                        self.assertIn(fragment, anchors(resolved), "no such heading")


if __name__ == "__main__":
    unittest.main()
