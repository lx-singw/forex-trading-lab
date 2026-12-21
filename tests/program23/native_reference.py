"""Offline, test-only witnesses from the committed C00 and CASH definitions.

The S10 adapter has no dependency on this module. Read Git objects locally,
verify the complete blob before parsing it and extract only the listed rules
into a private namespace. No study entry point or checkout module is loaded.
"""

import ast
from datetime import datetime, timezone
from functools import cache
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from types import MappingProxyType

from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.events import Quote


BASE = "343f1a0ba6d7b2fafca901af1c6067751e9ae99a"
_ROOT = Path(__file__).resolve().parents[2]
_SRC = "src/forex_demo_lab/"
PINS = MappingProxyType({
    "docs/BASELINE.md": "0624fde7cce1f9406a357668f5dfed3cde8f1893a769ddfd697fe6eef7f8abc0",
    "docs/comlucro/BENCHMARKS.md":
        "852206bf0ba13bc4968c063315c43611b5b7788a4a1289c3811fa97645440c20",
    "docs/STRATEGY-COMBINATION-115-PROTOCOL.md":
        "07c256c1dfff96e014083348fd73a4fc3c3a77b5c3b22d45e587a43e331f2a62",
    "config/research-candidates-008.json":
        "c08360d16382372b7ddb4d5bfd487504b7db2d24bcd51010634c46f3a7c70261",
    "config/research-candidates-117.json":
        "fc9629f0922700e9ea8118cbf23460f550870a5ecf17ff14e6246833766faf6f",
    "config/tick-pilot-003.json":
        "e1c4a55e47dc50bd6bd77c8385bdcb24750806b5d3c109dce49c8113c099becc",
    "config/tick-pilot-003-adverse.json":
        "1812e8d74f9e02dd5a3fa4d8028ae16fd868603da1a7a027954e3b44071a46f3",
    _SRC + "model.py": "6563908f38431a036eb0438ea8c10fe42da8a97b85e2fd6979b684a8e959c70e",
    _SRC + "strategies.py": "ab42752a8a478ce587ceb667e98bdabd349b6cd599d03cb4817960128d04a5f6",
    _SRC + "simulation.py": "ab3f0fa4136ade27314ea4f8b14a544b85d668a9921d1babbf9abb6f3a583190",
    _SRC + "tick_simulation.py":
        "10b695870b40e74e1466f694099c5b8c76501fdf362db3978aec286f47480ee7",
    _SRC + "research_simulation.py":
        "2b3efc99ac69bc37e0d14434c8a72e7596ed8fddc596fd0ab461630ad2eed82b",
    _SRC + "execution_metrics.py":
        "60a0c81328518c67b85c99d7e5c51402644e02b0d3996d48ab421f139d168bf0",
    _SRC + "shadow_engine_113.py":
        "d34d8e4508db86511dfc3b2f0b59cb63f99153650b681938b02707d0aa6303a4",
    _SRC + "strategy_combination_115.py":
        "0c12c51c3589d96fed5a03b74978f89ceeaaea26c07ea2c8eb6637c0d3f76a02",
})


@cache
def _blob(path):
    expected = PINS[path]
    raw = subprocess.check_output(
        ["git", "--no-replace-objects", "cat-file", "blob", BASE + ":" + path],
        cwd=_ROOT, env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
    )
    if sha256(raw).hexdigest() != expected:
        raise AssertionError("native reference binding changed")
    return raw


def verify():
    for path in PINS:
        _blob(path)


_RULES = {
    "model": ("Config", "timestamp", "Bar", "signal", "size_lots"),
    "strategies": ("CANDIDATES", "MINIMUM_BARS", "Decision", "decide"),
    "simulation": ("Position", "Simulator"),
    "tick_simulation": ("TickSimulator",),
    "research_simulation": ("ResearchTickSimulator",),
    "execution_metrics": ("METRIC_VERSION", "_ExecutableFillEquity",
                          "ExecutableEquityResearchTickSimulator"),
    "shadow_engine_113": ("_canonical",),
    "strategy_combination_115": ("MEMBERS", "RULES", "_vote", "arbitrate"),
}


@cache
def _definitions():
    verify()
    # Supply standard library names explicitly. Relative imports would resolve
    # to the mutable checkout and are deliberately absent from the extracted AST.
    import dataclasses
    import datetime as times
    import decimal
    import hashlib
    import math
    import types
    import zoneinfo

    env = dict(__name__=__name__, json=json, math=math, hashlib=hashlib,
               asdict=dataclasses.asdict, dataclass=dataclasses.dataclass, replace=dataclasses.replace,
               date=times.date, datetime=datetime, timezone=timezone, timedelta=times.timedelta,
               Decimal=decimal.Decimal, ROUND_FLOOR=decimal.ROUND_FLOOR,
               SimpleNamespace=types.SimpleNamespace, ZoneInfo=zoneinfo.ZoneInfo)
    for module, names in _RULES.items():
        path = _SRC + module + ".py"
        nodes = []
        for node in ast.parse(_blob(path), filename=path).body:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef)):
                name = node.name
            elif isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
                name = node.targets[0].id
            else:
                continue
            if name in names:
                nodes.append(node)
        if len(nodes) != len(names):
            raise AssertionError("incomplete native reference")
        exec(compile(ast.Module(body=nodes, type_ignores=[]), BASE + ":" + path, "exec"), env)
    return MappingProxyType(env)


def _config(profile):
    suffix = {"base": "", "adverse": "-adverse"}[profile]
    raw = _blob(f"config/tick-pilot-003{suffix}.json")
    return _definitions()["Config"](**json.loads(raw))


def decide(bars, profile="base"):
    """Uncensored pure 008 decision in native price units, including warmup."""
    rules = _definitions()
    history = []
    for b in bars:
        if (type(b) is not Bar or b.symbol != "EURUSD" or b.frame != "H1"
                or b.end_ms != b.start_ms + 3_600_000 or b.start_ms % 3_600_000):
            raise ValueError("native decision needs complete EURUSD H1 bid bars")
        at = datetime.fromtimestamp(b.start_ms // 1000, timezone.utc)
        # The closed-bar C00 signal never consumes the spread field.
        history.append(rules["Bar"](at, b.open / 100000, b.high / 100000,
                                    b.low / 100000, b.close / 100000, 0.0))
    return rules["decide"]("C00", history, _config(profile))


def engine(profile="base", evaluation_start_ms=0):
    """019B corrected equity, 201 observed hours and the 003 trial economics."""
    cls = _definitions()["ExecutableEquityResearchTickSimulator"]
    return cls(_config(profile), candidate="C00", evaluation_start_ms=evaluation_start_ms)


def step(engine, quote, *, sequence=None):
    """One invented native tick, indexed without watermarks or scheduler messages."""
    if (type(quote) is not Quote or quote.symbol != "EURUSD" or not quote.tradeable
            or quote.source_error_ms):
        raise ValueError("native tick requires a single known EURUSD quote")
    if sequence is None:
        sequence = 0 if engine.last_tick is None else engine.last_tick["sequence"] + 1
    return engine.step_tick(dict(sequence=sequence, time_msc=quote.source_ms,
                                 bid=quote.bid / 100000, ask=quote.ask / 100000))


def restore(engine):
    return type(engine).restore(engine.checkpoint(), engine.config, candidate="C00",
                                evaluation_start_ms=engine.evaluation_start_ms)


def cash(sides=(1, 1, 1)):
    """Exercise the pure 115 rule against supplied C00, C05 and C06 votes."""
    rules = _definitions()
    votes = {member: rules["Decision"](s, 0.001 if s else 0.0, "invented", {})
             for member, s in zip(rules["MEMBERS"], sides, strict=True)}
    return rules["arbitrate"]("CASH", votes)
