"""Check only the S01 inventory against committed text. No lab imports or replay."""

import csv
import hashlib
import itertools
import os
from pathlib import Path
import re
import subprocess
import sys
from collections import Counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "77e7d6a7fde1f77d762700aa872e0bbdb05fd335"
SETS = {"CL": "comlucro", "JEA": "jeafx", "IE": "inter-equity",
        "TM": "trader-mayne", "ICT": "ict"}
QUESTIONS = {"CL": 84, "JEA": 105, "IE": 92, "TM": 84, "ICT": 74}
# Independent S01 recount, sorted lines without a final newline.
CASE_HASH = "3eefbf8ab8003a76470fb90dc105b34018c2642e853fb53e7ec357206308abac"
FAMILY_HASH = "4ce6d906370a4a05f5905dd403af133ee577cda7e16fad7b3c9224a688a9d28d"
QUESTION_HASH = "6eac94d39a4e829560bfd74ecca1ffab9c3b645a51bb5de4e2b1376e58d7966c"
# Bind descriptive fields and source paths too, including shared paths that
# could disappear from one row without changing the overall set of sources.
FROZEN = {
    "controls.csv": "b6648c5d5adeb946074d6f25f6cf69e5cf716967bc7579fb9a968ceb4c83e5a1",
    "exclusions.csv": "51163df8484af7367908f1ba2c7c7ce85f8304cd27101661fa6e04e5a1fbd456",
    "participants.csv": "2e613ed79e39c55e42f060b15df76c18a66f889af6c88619797ac4fd6a05b5ff",
    "questions.csv": "9c284927154311ba741ceb6cf1c315bd33c5d255651d7211af2ae7317268b350",
    "sources.sha256": "e97a5089871582aecc4fe80cb5c6e443b1cafa07480ef49535fc5e26312b3e2c",
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def git(*args):
    return subprocess.check_output(
        ["git", "--no-replace-objects", *args], cwd=ROOT,
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
    )


def digest(items):
    return hashlib.sha256("\n".join(sorted(items)).encode()).hexdigest()


def rows(name, key="id"):
    with (HERE / (name + ".csv")).open(encoding="utf8", newline="") as f:
        data = list(csv.DictReader(f, strict=True))
    require(data and all(None not in r and None not in r.values() and r[key]
                         for r in data), f"missing fields in {name}")
    require(len(data) == len({r[key] for r in data}), f"duplicate {key} in {name}")
    return data


def sources(controls, exclusions):
    # Never use working-tree copies of parked code, or import them.
    folders = ["docs/" + folder for folder in SETS.values()]
    paths = set(git("ls-tree", "-r", "--name-only", BASE, "--",
                    *folders, "docs/strategy-program").decode().splitlines())
    paths.update({"AGENTS.md", "docs/PLAN.md", "docs/CONTEXT.md",
                  "docs/STRATEGY-COMPARISON-23.md", "docs/RESEARCH-091-POLICY.md",
                  "docs/trendline/SOURCE-247-PLAN.md", "config/tick-pilot-003.json",
                  "config/tick-pilot-003-adverse.json"})
    for row in controls + exclusions:
        paths.update(row["source_paths"].split("|"))
    text, hashes = {}, []
    for path in sorted(paths):
        require(re.fullmatch(r"(AGENTS\.md|docs/[\w./-]+\.md|config/[\w-]+\.json|"
                             r"src/forex_demo_lab/[\w/-]+\.py)", path)
                and ".." not in path, f"unexpected source path {path}")
        blob = git("cat-file", "blob", f"{BASE}:{path}")
        hashes.append(f"{hashlib.sha256(blob).hexdigest()}  {path}")
        text[path] = blob.decode()
    require((HERE / "sources.sha256").read_text().splitlines() == hashes,
            "source set or committed-byte digest mismatch")
    return text


def check_participants(records, text):
    original = text["docs/STRATEGY-COMPARISON-23.md"]
    chart = re.findall(r"^\| \[([A-Z]+-[A-H])\]\(([^)]+)\) \| (\d) \| "
                       r"(Yes|No) \| (Limit|Market) \|", original, re.M)
    index = [(r["id"], r["chapter"].removeprefix("docs/"), r["family"][1:],
              r["sweep"], r["order"]) for r in records]
    require(sorted(chart) == sorted(index), "policy, chapter, family, sweep or order mismatch")
    require(digest(r["id"] + ":" + r["family"] for r in records) == FAMILY_HASH,
            "independent family map mismatch")
    cases = set()
    for ed, folder in SETS.items():
        root = f"docs/{folder}/"
        ids = re.findall(r"^\| ([A-Z]\d\d) \|", text[root + "VERIFICATION.md"], re.M)
        require(len(ids) == len(set(ids)), f"duplicate source case in {ed}")
        cases.update(ed + "/" + i for i in ids)
        for r in records:
            if not r["id"].startswith(ed + "-"):
                continue
            letter = r["id"].split("-")[1]
            chapter = root + f"strategies/{letter}.md"
            body = text[chapter]
            require(r["chapter"] == chapter and body.splitlines()[0].endswith(" · " + r["title"]),
                    f"wrong chapter or title for {r['id']}")
            anchors = {re.sub(r"[^\w\s-]", "", h.lower()).replace(" ", "-")
                       for h in re.findall(r"^## (.+)$", body, re.M)}
            require(r["example"] in {chapter + "#" + a for a in anchors},
                    f"missing worked example for {r['id']}")
            prefixes = (letter, {"CL": "S", "ICT": "Q"}.get(ed, "G"),
                        "E" if ed == "CL" else "X", "V")
            for field, prefix in zip(("entry", "shared", "execution", "study"), prefixes):
                group = sorted(i for i in ids if i[0] == prefix)
                require(group and r[field + "_cases"] == group[0] + "-" + group[-1],
                        f"case range mismatch for {r['id']} {field}")
    require(digest(cases) == CASE_HASH, "independent case set mismatch")
    return len(cases)


def check_inventory(controls, questions, participants, text):
    candidates = {r["id"] for r in participants}
    registry = text["docs/strategy-program/COMPARATORS.md"]
    groups = {}
    for group, heading in (("core", "Twelve incumbent"), ("optional", "Ten conditional")):
        section = registry.split("## " + heading)[1].split("\n## ")[0]
        expected = re.findall(r"^\| ([A-Z]\w+) \|", section, re.M)
        groups[group] = {r["id"] for r in controls if r["kind"] == group}
        require(groups[group] == set(expected) - {"ID"},
                f"wrong {group} membership")
    matched = {r["id"]: r["parent"] for r in controls if r["kind"] == "matched"}
    counts = len(groups["core"]), len(matched), len(groups["optional"])
    require(len(controls) == 29 and counts == (12, 7, 10), "control counts")
    all_ids = candidates | {r["id"] for r in controls}
    require(len(all_ids) == 52, "overlapping account IDs")
    names = {}
    for r in controls:
        require(r["definition"] and r["source_label"], f"incomplete control {r['id']}")
        for name in [r["id"], r["source_label"], *r["aliases"].split("|")]:
            if name:
                require(name not in candidates and names.setdefault(name, r["id"]) == r["id"],
                        f"ambiguous alias {name}")
        if r["kind"] == "matched":
            require(r["id"] == r["parent"].split("-")[0] + "-" + r["source_label"],
                    f"unqualified match {r['id']}")
        else:
            require(not r["parent"], f"unexpected parent {r['id']}")
    require(len(names) == 51, "control name count")
    require(names["B50"] == "TM-B50" and names["ICT-B50"] == "ICT-B50-ICT", "B50 aliases")
    for r in questions:
        a, b = r["candidate"], r["reference"]
        ed = a.split("-")[0]
        require(a in candidates and b in all_ids and r["id"] == a + ">" + b,
                f"bad question {r['id']}")
        if b in matched:
            require(matched[b] == a, f"incorrect parent {b}")
        ref = f"docs/{SETS[ed]}/STUDY.md"
        line = QUESTIONS[ed]
        require(r["source"] == f"{ref}#L{line}" and
                "adverse" in text[ref].splitlines()[line - 1], f"study reference {a}")
    require(digest(r["id"] for r in questions) == QUESTION_HASH,
            "independent directed question set mismatch")
    costs = ("base", "adverse")
    partitions = ("development", "validation")
    core = all_ids - groups["optional"]
    cells = [len(set(itertools.product(g, costs, partitions))) for g in (core, all_ids)]
    pairs = [len(set(itertools.combinations(sorted(candidates), 2)))]
    pairs += [len(set(itertools.product(candidates, groups[g]))) for g in ("core", "optional")]
    require(cells == [168, 208] and pairs == [253, 276, 230], "study budget")
    return cells, pairs


def main():
    for name, expected in FROZEN.items():
        path = HERE / name
        require(not path.is_symlink() and hashlib.sha256(path.read_bytes()).hexdigest() == expected,
                f"frozen inventory changed: {name}")
    controls = rows("controls")
    exclusions = rows("exclusions", "scope")
    text = sources(controls, exclusions)
    participants, questions = rows("participants"), rows("questions")
    count = check_participants(participants, text)
    cells, pairs = check_inventory(controls, questions, participants, text)
    print(f"{len(text)} pinned sources, {len(participants)} policies, {count} cases")
    print("Families", dict(sorted(Counter(r["family"] for r in participants).items())))
    print("Control groups", dict(Counter(r["kind"] for r in controls)))
    print(f"{len(exclusions)} exclusion records, {len(questions)} directed questions")
    print(f"Planned cells {cells}, requested pairs per panel {pairs}. No market inputs.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, IndexError, csv.Error, subprocess.CalledProcessError) as exc:
        sys.exit(f"S01 verification failed: {exc}")
