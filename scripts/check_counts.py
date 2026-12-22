#!/usr/bin/env python3
"""Check (or rewrite) the rule and fixture counts quoted in shared docs.

The registry in loophalt.py is the single source of truth for rule
counts. Counts quoted in README.md, pyproject.toml, action.yml, the
skill file and its REFERENCE.md heading are generated from it --
contributor PRs must NOT edit those numbers by hand (every PR touching the same line is what
made merges conflict). The maintainer runs --write after merging
rule PRs, or at release time; CI runs --check on pushes to main.

The fixture count in the README project layout is generated the
same way from the files under tests/fixtures/, so it cannot go
stale when a fixture PR merges.

Usage:
    python3 scripts/check_counts.py           # check, exit 1 on drift
    python3 scripts/check_counts.py --write   # rewrite counts in place
"""
import ast
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COUNT_FILES = ["README.md", "pyproject.toml", "action.yml",
               os.path.join("skills", "loophalt-security-scan", "SKILL.md"),
               os.path.join("skills", "loophalt-security-scan",
                            "REFERENCE.md")]
COUNT_RE = re.compile(r"\b\d+ rules\b")
FIXTURE_RE = re.compile(
    r"# \d+ fixtures \(\d+ vulnerable \+ \d+ clean \+ \d+ other\)")
# The README and skill REFERENCE rule-table headings ("## Rules (140)")
# are counts too, but they do not match COUNT_RE ("<n> rules"), so they
# drifted unnoticed.
RULES_HEADING_RE = re.compile(r"^## Rules \(\d+\)", re.MULTILINE)


def registry_counts():
    with open(os.path.join(ROOT, "loophalt.py"), encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    counts = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1:
            continue
        name = getattr(node.targets[0], "id", "")
        if name == "RULES":
            counts["rules"] = len(node.value.elts)
        elif name == "RULE_CWE":
            counts["cwe"] = len(node.value.keys)
    return counts


def fixture_counts():
    fixtures_dir = os.path.join(ROOT, "tests", "fixtures")
    names = [name for name in os.listdir(fixtures_dir)
             if name != "README.md"
             and os.path.isfile(os.path.join(fixtures_dir, name))]
    vulnerable = sum(1 for name in names if "vuln" in name)
    clean = sum(1 for name in names if "clean" in name)
    return len(names), vulnerable, clean, len(names) - vulnerable - clean


def main(argv):
    write = "--write" in argv
    counts = registry_counts()
    if counts.get("rules") != counts.get("cwe"):
        print("RULES (%s) and RULE_CWE (%s) disagree" %
              (counts.get("rules"), counts.get("cwe")))
        return 1
    total = counts["rules"]
    fixtures = fixture_counts()
    fixture_line = "# %d fixtures (%d vulnerable + %d clean + %d other)" % fixtures
    drift = []
    for rel in COUNT_FILES:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        fixed = COUNT_RE.sub("%d rules" % total, text)
        if rel == "README.md":
            fixed = FIXTURE_RE.sub(fixture_line, fixed)
        if rel == "README.md" or rel.endswith("REFERENCE.md"):
            fixed = RULES_HEADING_RE.sub("## Rules (%d)" % total, fixed)
        if fixed != text:
            drift.append(rel)
            if write:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(fixed)
    if drift and not write:
        print("count drift (registry has %d rules, %d fixtures): %s" %
              (total, fixtures[0], ", ".join(drift)))
        print("run: python3 scripts/check_counts.py --write")
        return 1
    print("counts OK: %d rules, %d fixtures%s" %
          (total, fixtures[0],
           " (rewrote %s)" % ", ".join(drift) if drift else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
