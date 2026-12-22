"""Independent Q review of the S29 invented daily panel and all study decisions.

Only the frozen public conventions and standard library are used. The caller
admits an intact synthetic audit directory and checks its publication seals.
"""

import csv
import json
from collections import Counter
from datetime import date, timedelta
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple


BLOCKS = [20, 5, 60]
DRAWS = 50_000
PCG = "P23-PCG64-XSL-RR-v1"
SEED = 20261221
DAYS = {"development": [10991], "validation": [11025, 11026]}
PROFILES = ["base", "adverse"]
DAILY_HEADER = "partition,profile,policy,date_utc,prior_usd,change_usd,equity_usd,ledger"
ROOT = Path(__file__).resolve().parents[1]


def _expect(actual, expected, field):
    # JSON types matter. Python equality alone accepts True as 1 and 0.0 as 0.
    if json.dumps(actual, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise ValueError("S30 independent mismatch in " + field)


def _unique(items):
    fields = dict(items)
    if len(fields) != len(items):
        raise ValueError("S30 duplicate JSON key")
    return fields


def _register(name, digest):
    data = (ROOT / name).read_bytes()
    _expect(sha256(data).hexdigest(), digest, name)
    return list(csv.DictReader(data.decode("utf-8").splitlines()))


def _design():
    accounts = _register(
        "s27/accounts.csv", "3011e6ddce17432a6974d330551cb22df68561188ca2a0da9be472618073163e"
    )
    core = [row["id"] for role in ("candidate", "matched", "incumbent")
            for row in accounts if row["role"] == role]
    questions = _register(
        "s01/questions.csv", "9c284927154311ba741ceb6cf1c315bd33c5d255651d7211af2ae7317268b350"
    )
    pairs = {q["id"]: (q["candidate"], q["reference"]) for q in questions}
    _expect([len(set(core)), len(pairs)], [42, 57], "register size")
    _expect(list(pairs), [a + ">" + b for a, b in pairs.values()], "direction")
    return core, pairs


def _uniform_stream():
    # Published post-initialization state for seed 20261221, S28 INFERENCE.
    state = 191736102045510426680552993915670791773
    size = 1 << 64

    def uniform(bound):
        nonlocal state
        limit = size - size % bound
        while True:
            state = (47026247687942121848144207491837523525 * state
                     + 73243756881998895577771214811386004613) % (1 << 128)
            high, low = divmod(state, size)
            rotation = high >> 58
            prefix, suffix = divmod(high ^ low, 1 << rotation)
            word = (suffix << (64 - rotation)) + prefix
            if word < limit:
                return word % bound

    return uniform


def _draws(length, block):
    """Hash the actual ordered paths, then group equal paths for exact integration."""
    uniform = _uniform_stream()
    receipt = sha256()
    paths = Counter()
    for _ in range(DRAWS):
        indices = [uniform(length)]
        while len(indices) < length:
            if uniform(block) == 0:
                indices.append(uniform(length))
            else:
                indices.append((indices[-1] + 1) % length)
        for i in indices:
            receipt.update(i.to_bytes(4, "little"))
        paths[tuple(indices)] += 1
    return paths, receipt.hexdigest()


def _effect(column, paths):
    n = len(column)
    mean = sum(column, Fraction()) / n
    if len(set(column)) == 1:
        return dict(status="zero-variance", mean=str(mean), p="1",
                    low=None, high=None, exceedances=None)
    distribution = Counter()
    hits = 0
    for indices, count in paths.items():
        value = sum((column[i] for i in indices), Fraction()) / n
        distribution[value] += count
        if value - mean >= mean:
            hits += count

    def percentile(tail):
        cumulative = 0
        for value, count in sorted(distribution.items()):
            cumulative += count
            if 40 * cumulative >= tail * DRAWS:
                return str(value)
        raise ValueError("S30 incomplete bootstrap distribution")

    return dict(status="tested", mean=str(mean), p=str(Fraction(hits + 1, DRAWS + 1)),
                low=percentile(1), high=percentile(39), exceedances=hits)


def _holm(probabilities):
    _expect(len(probabilities), 57, "Holm family")
    adjusted = Fraction()
    decisions = {}
    for rank, (p, key) in enumerate(sorted((p, k) for k, p in probabilities.items()), 1):
        remaining = 58 - rank
        adjusted = min(Fraction(1), max(adjusted, p * remaining))
        # The cumulative maximum implements the stop even for a later passing p.
        decisions[key] = dict(rank=rank, threshold=str(Fraction(1, 20 * remaining)),
                              adjusted=str(adjusted), reject=adjusted <= Fraction(1, 20))
    return decisions


def _run(columns, block):
    n = len(DAYS["validation"])
    if any(len(column) != n for column in columns.values()):
        raise ValueError("S30 uneven paired columns")
    paths, receipt = _draws(n, block)
    effects = {key: _effect(values, paths) for key, values in columns.items()}
    decisions = _holm({key: Fraction(v["p"]) for key, v in effects.items()})
    results = [dict(id=k, **effects[k], **decisions[k]) for k in sorted(columns)]
    return dict(block=block, draws=DRAWS, generator=PCG, seed=SEED,
                index_digest=receipt, length=n, results=results)


class _Account(NamedTuple):
    daily: list[Fraction]
    active: list[int]
    opportunities: list[dict]

    @property
    def parents(self):
        return [p for p in self.opportunities if p["fill"]]

    @property
    def net(self):
        return sum(self.daily)

    @property
    def without_winner(self):
        best = max((Fraction(p["net"]) for p in self.parents), default=0)
        return self.net - max(best, 0)


def _account(cell, daily, partition, profile, policy):
    """Reconstruct changes from consecutive equity levels on the fixed S29 grid."""
    days = DAYS[partition]
    o = cell["outcome"]
    identity = [partition, profile, policy]
    _expect([o["partition"], o["profile"], o["policy"]], identity, "account")
    _expect(o["days"], days, "account dates")
    equity = Fraction(10_000)
    values = []
    for day in days:
        row = next(daily, None)
        if row is None:
            raise ValueError("S30 missing daily mark")
        stamp = (date(1970, 1, 1) + timedelta(days=day)).isoformat()
        end = Fraction(row[6])
        change = end - equity
        _expect(row, identity + [stamp, str(equity), str(change), str(end),
                                 cell["ledger_digest"]], "daily mark")
        values.append(change)
        equity = end
    _expect(o["daily"], list(map(str, values)), "daily differences")
    parents = [p for p in o["opportunities"] if p["fill"]]
    status = "complete-with-trades" if parents else "complete-without-trades"
    _expect([cell["status"], o["status"], o["liabilities"]], [status, status, 0], "status")
    _expect([o["trades"], o["year_counts"]], [len(parents), [[2000, len(parents)]]], "trades")
    active = [d for d in days if any(p["entry_ms"] // 86_400_000 <= d
                                    <= p["exit_ms"] // 86_400_000 for p in parents)]
    _expect(o["active_days"], active, "active dates")
    account = _Account(values, active, o["opportunities"])
    realized = sum(Fraction(p["net"]) for p in parents)
    _expect([o["net"], str(realized), o["without_best_trade"]],
            [str(account.net), str(account.net), str(account.without_winner)], "parent amounts")
    if not parents:
        _expect(values == [0] * len(days), True, "idle equity")
    # All S29 paths have zero or one parent, no partials and modest event losses.
    _expect([p["partial_exits"] for p in parents], [[] for _ in parents], "partial exits")
    if len(parents) > 1 or not 0 <= Fraction(o["max_drawdown"]) <= Fraction(1, 10):
        raise ValueError("S30 unexpected parent count or drawdown")
    return account


def _accounts(report, daily, partition, core, withheld):
    _expect([p["profile"] for p in report["panels"]], PROFILES, "profiles")
    accounts = {}
    for panel in report["panels"]:
        profile = panel["profile"]
        cells = panel["cells"]
        _expect([c["policy"] for c in cells], core + withheld, "policies")
        for cell in cells[len(core):]:
            _expect([cell["status"], cell["outcome"]], ["withheld", None], "withheld")
        for policy, cell in zip(core, cells[:len(core)], strict=True):
            accounts[profile, policy] = _account(cell, daily, partition, profile, policy)
    return accounts


def _sensitivity(accounts, policy):
    base, adverse = accounts["base", policy], accounts["adverse", policy]
    # S29 allows just one populated path per cell, with an entry price change.
    first = None
    for left, right in zip(base.opportunities, adverse.opportunities, strict=True):
        if not left["fill"]:
            _expect(left, right, "unfilled opportunity")
            continue
        except_amounts = {"entry", "exit", "net", "steps"}
        _expect({k: v for k, v in left.items() if k not in except_amounts},
                {k: v for k, v in right.items() if k not in except_amounts}, "cost path")
        _expect(left["entry"] != right["entry"], True, "entry difference")
        first = [left["entry_ms"], "entry"]
    a, b = base.net, adverse.net
    return dict(policy=policy, adverse_minus_base=str(b - a), first_change=first,
                sign_changed=(a > 0, a < 0) != (b > 0, b < 0))


def _screen(accounts, partition, policy, references, confirmed):
    # Both fixed windows are inside 2000-Q1. Neither covers one full year.
    failures = ["descriptive-only"] if partition == "development" else []
    failures.append("short-horizon")
    if len(DAYS[partition]) < 400:
        failures.append("short-calendar")
    for cost in PROFILES:
        account = accounts[cost, policy]
        if len(account.parents) < 100:
            failures.append(cost + "-trade-count")
        if account.net <= 0:
            failures.append(cost + "-nonpositive")
    if accounts["adverse", policy].without_winner <= 0:
        failures.append("winner-concentration")
    cash, benchmark, *extra = references
    _expect([cash, benchmark], ["CASH", "C00"], "benchmark direction")
    for other in (cash, benchmark):
        if (policy, other) not in confirmed:
            failures.append("unconfirmed-" + other)
    limits = []
    opponent = None
    if extra:
        opponent, = extra
        if (policy, opponent) not in confirmed:
            limits.append("unconfirmed-" + opponent)
        for cost in PROFILES:
            if len(accounts[cost, opponent].parents) < 100:
                limits.append(cost + "-opponent-sample")
        limits.append("review-opportunity-differences")
    return dict(policy=policy, failures=failures, additional=opponent,
                additional_failures=limits, disposition="inconclusive")


def _study(partition, pairs, accounts):
    validation = partition == "validation"
    columns = {}
    if validation:
        for key, (a, b) in pairs.items():
            left, right = accounts["adverse", a].daily, accounts["adverse", b].daily
            columns[key] = [x - y for x, y in zip(left, right, strict=True)]
    runs = [_run(columns, block) for block in BLOCKS] if validation else []
    outcomes = {k: [] for k in pairs}
    for run in runs:
        for row in run["results"]:
            outcomes[row["id"]].append(row["reject"])

    confirmed = set()
    questions = []
    opponents = {}
    for key, (a, b) in pairs.items():
        opponents.setdefault(a, []).append(b)
        q = dict(id=key, reason="descriptive-only", active_days=None, nonzero_days=None,
                 all_blocks_positive=None, decisions_agree=None, by_year=[], by_quarter=[])
        if validation:
            diffs = columns[key]
            total = str(sum(diffs))
            active = set(accounts["adverse", a].active) | set(accounts["adverse", b].active)
            q.update(active_days=len(active), nonzero_days=sum(v != 0 for v in diffs),
                     by_year=[["2000", total]], by_quarter=[["2000-Q1", total]],
                     reason="zero-variance")
            if len(set(diffs)) > 1:
                positive = sum(diffs) > 0 and all(outcomes[key])
                q.update(reason="tested", decisions_agree=len(set(outcomes[key])) == 1,
                         all_blocks_positive=positive)
                if positive:
                    confirmed.add((a, b))
        questions.append(q)
    screens = [_screen(accounts, partition, a, refs, confirmed) for a, refs in opponents.items()]
    return dict(questions=questions, screens=screens, runs=runs)


def _compare(report, expected):
    _expect(report["questions"], expected["questions"], "registered questions")
    _expect(report["screens"], expected["screens"], "policy and additional screens")
    _expect(len(report["runs"]), len(expected["runs"]), "run count")
    for actual, run in zip(report["runs"], expected["runs"], strict=True):
        _expect(actual, run, f"bootstrap block {run['block']}")


def _audit(folder):
    def read(name):
        path = folder / name
        if path.is_symlink() or not path.is_file():
            raise ValueError("S30 missing or aliased export")
        return path.read_text(encoding="utf-8")

    core, pairs = _design()
    manifest = json.loads(read("manifest.json"), object_pairs_hook=_unique)
    _expect([manifest["study"], manifest["mode"], manifest["owner_authorization"],
             manifest["data_admission"],
             manifest["historical_trials"], manifest["core"], manifest["profiles"]],
            ["P23-S29/invented/v1", "invented", "invented-only", False, 0, core, PROFILES], "scope")
    _expect(manifest["inference"],
            dict(blocks=BLOCKS, draws=DRAWS, seed=SEED, slots=57, generator=PCG,
                 primary="validation/adverse", method="Holm 5%"), "inference design")
    withheld = manifest["withheld"]
    _expect([len(withheld), len(set(withheld) - set(core))], [10, 10], "withheld inventory")
    daily = csv.reader(read("daily.csv").splitlines(), strict=True)
    _expect(next(daily, None), DAILY_HEADER.split(","), "daily columns")
    policy_screens = additional_screens = 0
    for partition, schedule in zip(DAYS, manifest["schedule"], strict=True):
        data = json.loads(read(partition + ".json"), object_pairs_hook=_unique)
        _expect([data["scope"], data["historical_cells"], data["qualified"], data["initial_usd"],
                 data["primary"], data["adjustment"]],
                ["INVENTED_ONLY", 0, False, 10000, "adverse validation, left minus right, 20 days",
                 dict(alpha="1/20", method="Holm", slots=57)], "report scope")
        report = data["report"]
        _expect([data["day_epoch"], data["time_zone"], data["daily_unit"], report["rules"]],
                ["1970-01-01", "UTC", "bp on initial capital (1 bp = 1 USD)", "P23-G0.1"], "units")
        _expect(report["calendar"], dict(partition=partition, days=DAYS[partition], closures=[]),
                "report calendar")
        _expect([schedule["scope"]["partition"], schedule["days"], schedule["input_digest"]],
                [partition, DAYS[partition], report["input_digest"]], "schedule")
        accounts = _accounts(report, daily, partition, core, withheld)
        _expect(report["sensitivity"], [_sensitivity(accounts, p) for p in core],
                "base and adverse comparison")
        expected = _study(partition, pairs, accounts)
        _compare(report, expected)
        policy_screens += len(expected["screens"])
        additional_screens += sum(s["additional"] is not None for s in expected["screens"])
        runs = expected["runs"]
        receipts = [r["index_digest"] for r in runs]
        _expect(schedule["shared_draws"], receipts, "manifest bootstrap receipts")
        _expect(len(data["run_digests"]), len(runs), "run binding count")
    _expect(next(daily, None), None, "extra daily marks")
    return dict(daily_marks=daily.line_num - 1, policy_screens=policy_screens,
                additional_screens=additional_screens, questions=len(pairs),
                results=sum(len(r["results"]) for r in runs),
                indices=sum(r["draws"] * r["length"] for r in runs),
                index_digests=receipts)


def check(folder: Path):
    """Verify a caller-admitted synthetic S29 directory using only fixed filenames."""
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("S30 expected an audit directory")
    try:
        return _audit(folder)
    except (LookupError, TypeError, ZeroDivisionError, csv.Error) as exc:
        raise ValueError("S30 malformed export") from exc
