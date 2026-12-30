#!/usr/bin/env python3
"""Reject private assistant instructions and local secrets in the Git index."""

import argparse
import pathlib
import re
import subprocess
import sys
import unittest


ASSISTANTS = re.compile(
    r"agent|codex|gemini|claude|copilot|cursor|windsurf|aider|continue|"
    r"opencode|qwen|warp|cline|roo|instruction|memory|skill|rules",
    re.IGNORECASE,
)
PRIVATE_DIRS = {
    ".private", "private", "secrets", ".agents", ".agent", ".codex",
    ".gemini", ".claude", ".cursor", ".windsurf", ".aider", ".continue",
    ".opencode", ".cline", ".roo",
}


def is_private(path):
    parts = pathlib.PurePosixPath(path).parts
    name = parts[-1].lower() if parts else ""
    if any(part.lower() in PRIVATE_DIRS for part in parts):
        return True
    if name.endswith((".md", ".mdx", ".markdown")) and ASSISTANTS.search(name):
        return True
    if name in {".cursorrules", ".windsurfrules", ".clinerules", ".roorules",
                ".aider.conf.yml", "credentials.json"}:
        return True
    if name == ".env" or (name.startswith(".env.") and name != ".env.example"):
        return True
    return name.startswith("secrets.") or name.endswith(
        (".pem", ".key", ".p12", ".pfx", ".keystore")
    )


class PrivacyTests(unittest.TestCase):
    def test_private_instructions_and_secrets(self):
        for path in ["AGENTS.md", "docs/agents.local.md", "Codex.MD",
                     "docs/GEMINI.md", "CLAUDE.markdown", "SKILL.md",
                     ".github/copilot-instructions.md", ".codex/settings.toml",
                     "private/notes.txt", ".env.production", "secrets.json",
                     "server.key", ".cursorrules"]:
            with self.subTest(path=path):
                self.assertTrue(is_private(path))

    def test_shared_project_files(self):
        for path in ["README.md", "docs/roadmap.md", "main.blood",
                     "package.blood", ".env.example", ".gitattributes",
                     "scripts/check-private-files.py", ".github/workflows/verify.yml"]:
            with self.subTest(path=path):
                self.assertFalse(is_private(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--staged", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(PrivacyTests)
        return 0 if unittest.TextTestRunner().run(suite).wasSuccessful() else 1
    command = ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"] \
        if args.staged else ["git", "ls-files", "-z"]
    paths = subprocess.check_output(command).decode("utf-8", "surrogateescape").split("\0")
    rejected = [path for path in paths if path and is_private(path)]
    if rejected:
        print("Private files must not be committed:", file=sys.stderr)
        for path in rejected:
            print(f"  {path}", file=sys.stderr)
        return 1
    print("Privacy check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
