"""P23-S04 trace joins against the immutable Phase 0 documentation."""

from collections import Counter
import csv
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess

from .harness import require

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/strategy-program/s04"
BASE = "d6d4bf079d09c5cd5fb6b92ff8a28d1b13123a87"
SOURCES = {"CL": "comlucro", "JEA": "jeafx", "IE": "inter-equity",
           "TM": "trader-mayne", "ICT": "ict"}
# Policy letter order, from the S11-S24 work packets.
SPRINTS = {"CL": (14, 14, 21), "JEA": (11, 13, 23, 13), "IE": (16, 16, 16),
           "TM": (18, 22, 24, 15, 18), "ICT": (20, 15, 12, 19, 23, 21, 17, 20)}
FIELDS = ("case", "kind", "scope", "topic", "sprint", "check", "variants", "sha256")


@cache
def frozen(name):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "cat-file", "blob", BASE + ":" + name],
        cwd=ROOT, env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
    )


def inventory(name):
    text = frozen("docs/strategy-program/s01/" + name + ".csv").decode("utf-8")
    return list(csv.DictReader(text.splitlines(), strict=True))


@dataclass(frozen=True)
class Source:
    path: str
    line: int
    digest: str
    kind: str
    owner: str | None  # one parent only for entry rows
    family: str | None


def sources():
    manifest = frozen("docs/strategy-program/s01/sources.sha256").decode().splitlines()
    pinned = {path: digest for digest, path in (line.split("  ") for line in manifest)}
    participants = inventory("participants")
    result = {}
    for group, folder in SOURCES.items():
        path = f"docs/{folder}/VERIFICATION.md"
        data = frozen(path)
        require(sha256(data).hexdigest() == pinned[path], f"{path}: changed since S01")
        require((ROOT / path).read_bytes() == data, f"{path}: local catalogue drift")
        # Derive ownership from S01 ranges. In particular CL/E is execution,
        # while TM/E and ICT/E are entries. Preserve non-numbered prose via the file pin.
        lookup = {}
        for p in participants:
            if not p["id"].startswith(group + "-"):
                continue
            for column, kind in (("shared", "chart"), ("entry", "entry"),
                                 ("execution", "execution"), ("study", "study")):
                lo, hi = p[column + "_cases"].split("-")
                require(lo[0] == hi[0], "cross-letter range")
                owner = (kind, p["id"], p["family"].lower()) if kind == "entry" else (kind, None, None)
                for n in range(int(lo[1:]), int(hi[1:]) + 1):
                    key = f"{lo[0]}{n:02}"
                    require(lookup.setdefault(key, owner) == owner, f"{group}/{key}: ownership")
        for line_number, line in enumerate(data.splitlines(), 1):
            match = re.match(rb"^\| ([A-Z]\d\d) \|", line)
            if match:
                local = match[1].decode()
                case = f"{group}/{local}"
                require(local in lookup, f"{case}: duplicate or extra source")
                result[case] = Source(path, line_number, sha256(line).hexdigest(), *lookup.pop(local))
        require(not lookup, f"{group}: missing sources {sorted(lookup)}")
    require(len(result) == 356, "source count")
    return result


def read_plans():
    plans = []
    for filename, entry in (("entries.csv", True), ("shared.csv", False)):
        with (DOC / filename).open(encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f, strict=True)
            require(tuple(reader.fieldnames) == FIELDS, filename)
            for row in reader:
                require(None not in row and all(row.values()), f"{filename}: malformed record")
                require((row["kind"] == "entry") == entry, f"{row['case']}: misplaced")
                plans.append(row)
    return plans


def validate(plans, originals):
    """Return the planned assertion/audit keys. No result status is inferred."""
    policies = {p["id"] for p in inventory("participants")}
    policies.update(c["id"] for c in inventory("controls") if c["kind"] == "matched")
    seen = set()
    targets = {}
    for row in plans:
        key = row["case"]
        require(key in originals and key not in seen, f"{key}: orphan or duplicate case")
        seen.add(key)
        src = originals[key]
        group = key.split("/")[0]
        require(row["kind"] == src.kind and row["sha256"] == src.digest,
                f"{key}: changed source or kind")
        require(re.fullmatch(r"S(0[5-9]|[12][0-9]|30)", row["sprint"]), f"{key}: assignment")
        require(row["check"] in ("test", "audit"), f"{key}: unassigned check")
        if src.owner:
            sprint = SPRINTS[group][ord(src.owner[-1]) - ord("A")]
            require(row["scope"] == src.owner and row["topic"] == src.family and
                    row["sprint"] == f"S{sprint}" and row["check"] == "test",
                    f"{key}: policy, family or sprint mismatch")
        else:
            scope = row["scope"].split("|")
            require(scope == [group + "/*"] or (len(set(scope)) == len(scope) and
                    all(p in policies and p.startswith(group + "-") for p in scope)),
                    f"{key}: scope")
            require(re.fullmatch("[a-z]+(-[a-z]+)*", row["topic"]), f"{key}: topic")
        labels = row["variants"].split("|")
        require(len(set(labels)) == len(labels) and all(v and v == v.strip() for v in labels),
                f"{key}: duplicate or empty variant")
        for i, label in enumerate(labels, 1):
            targets[f"{key}/{i:02}"] = (row["check"], row["sprint"], label)
    require(seen == set(originals), f"missing cases {sorted(set(originals) - seen)}")
    require(Counter(r["kind"] for r in plans) ==
            {"entry": 166, "chart": 60, "execution": 85, "study": 45}, "case categories")
    require(len(targets) == 1062, "variant count")
    return targets
