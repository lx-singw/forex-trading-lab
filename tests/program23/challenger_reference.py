"""Isolated S25 witnesses. Only invented data enters the pinned rules.

Extend the S10 test oracle from the same read-only Git revision. Keep each
module's globals separate so its CANDIDATES and VERSION cannot be replaced by
a later experiment. No checkout imports, old runners, fixtures or results.
"""

import ast
from copy import deepcopy
from dataclasses import asdict
from datetime import datetime, timezone
from functools import cache
from hashlib import sha256
import json
import os
from statistics import pstdev
import subprocess
from types import MappingProxyType, SimpleNamespace

from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.events import Quote

from . import native_reference as c00


BASE = c00.BASE
_SRC = c00._SRC
PINS = MappingProxyType({
    **c00.PINS,
    "config/baseline.json":
        "36908aa1742303a0e4b42fcbbde6e1c4e0e6f37fc47118de6845b6c77b6d5a5c",
    "config/research-candidates-028.json":
        "5ca1b3149174b5ac391f6016aa0382590ef05c3e3f01c2ac5cb2aa74933b74ff",
    "config/research-candidates-030.json":
        "1ea0714f925cd78885353972dc29c19cd62098335f31a832c90c252ff85d25a7",
    "docs/STRATEGY-EXPERIMENT-028-PROTOCOL.md":
        "101b3cd1fd1158934f4830ba7fe9a75b047e41088843b9def8cc560f9351c48a",
    "docs/EXIT-EXPERIMENT-030-PROTOCOL.md":
        "bfb00297329446622af17da0d5c864cdcd4038847540a287c3a114d61fa15a3f",
    "docs/SHADOW-ENGINE-113-PROTOCOL.md":
        "33b8e452ec6bacf54f1a2a018b17d0adbb2fb94d9cb6fe3cd2cd8cfa5a8732c9",
    "docs/STRATEGY-ADAPTER-114-PROTOCOL.md":
        "de49ebe34c9bc4a1ac9e60d3e3f5328a44d712edc1d741495c816bde088399bf",
    _SRC + "strategy_experiment_028.py":
        "1849f01de124f7fb67469333aa1ab818a999b3be97c251889406ff0a04d96814",
    _SRC + "exit_experiment_030.py":
        "d07e3d03ea711cac0cacb8f6a0b0a433791b9539c4638404bc15984744364a66",
    _SRC + "strategy_adapter_114.py":
        "c90528e7c0902d3f40a7757c2b60fc92f7e5faa797d3e96cb7bc0da0e87f088a",
})


@cache
def _blob(path):
    if path in c00.PINS:
        return c00._blob(path)
    expected = PINS[path]
    raw = subprocess.check_output(
        ["git", "--no-replace-objects", "cat-file", "blob", BASE + ":" + path],
        cwd=c00._ROOT, env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
    )
    if sha256(raw).hexdigest() != expected:
        raise AssertionError("native challenger reference binding changed")
    return raw


_RULES = {
    "strategies": (*c00._RULES["strategies"], "efficiency_mode", "_breakout", "_reentry"),
    "research_simulation": ("ResearchTickSimulator",),
    "execution_metrics": (*c00._RULES["execution_metrics"], "ExecutableEquityTickSimulator"),
    "strategy_experiment_028": ("CANDIDATES", "VERSION", "decision", "Experiment028Simulator"),
    "exit_experiment_030": ("CANDIDATES", "PARENTS", "VERSION", "protection", "Experiment030Simulator"),
    "shadow_engine_113": ("MAX_EVENTS", "(MIN_MS, MAX_MS)", "_integer", "_event", "scenarios",
                          "_CostedTicks", "Replay._tick"),
    "strategy_adapter_114": ("CANDIDATES", "WARMUP_HOURS", "_CandidateTicks"),
    "strategy_combination_115": (*c00._RULES["strategy_combination_115"], "VERSION", "_trace",
                                 "_CombinationTicks"),
}


@cache
def _definitions():
    for path in PINS:
        _blob(path)
    # S10 already supplies the pinned model, tick simulator and standard library.
    # Rebind consumers of decide to the full 008 decision tree, including C02–04.
    env = dict(c00._definitions(), __name__=__name__, pstdev=pstdev, deepcopy=deepcopy)
    for module, names in _RULES.items():
        path = _SRC + module + ".py"
        definitions = {}
        for node in ast.parse(_blob(path), filename=path).body:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef)):
                definitions[node.name] = node
                if node.name == "Replay":
                    for method in node.body:
                        if isinstance(method, ast.FunctionDef):
                            definitions["Replay." + method.name] = method
            elif isinstance(node, ast.Assign):
                definitions[ast.unparse(node.targets[0])] = node
        selected = ast.Module(body=[definitions[n] for n in names], type_ignores=[])
        env = env.copy()
        exec(compile(selected, BASE + ":" + path, "exec"), env)
    if asdict(env["Config"]()) != json.loads(_blob("config/baseline.json")):
        raise AssertionError("113 inherited cost assumptions changed")
    return MappingProxyType(env)


def decide(bars, policy, profile="base"):
    """Uncensored 008/028 signals, including the parents selected in 030."""
    rules = _definitions()
    history = []
    for b in bars:
        if (type(b) is not Bar or b.symbol != "EURUSD" or b.frame != "H1"
                or b.end_ms != b.start_ms + 3_600_000 or b.start_ms % 3_600_000):
            raise ValueError("native decision needs complete EURUSD H1 bid bars")
        history.append(rules["Bar"](datetime.fromtimestamp(b.start_ms // 1000, timezone.utc),
                                    b.open / 100000, b.high / 100000, b.low / 100000,
                                    b.close / 100000, 0.0))
    return _signal(history, policy, profile)


def uncensored(sim, profile):
    """Evaluate an occupied opening on the original engine's completed bars."""
    return _signal(sim.history, getattr(sim, "rule", sim.candidate), profile)


def _signal(history, policy, profile):
    rules = _definitions()
    if policy in rules["RULES"]:
        if len(history) < rules["WARMUP_HOURS"]:
            raise ValueError("115 arbitration requires warmup")
        config = rules["Config"](**rules["scenarios"]()[profile]["config"])
        votes = {m: rules["decision"](m, history, config) for m in rules["MEMBERS"]}
        return rules["arbitrate"](policy, votes)
    parent = rules["PARENTS"].get(policy, policy)
    fn = rules["decision"] if parent in ("C05", "C06") else rules["decide"]
    return fn(parent, history, c00._config(profile))


def arbitrate(policy, members):
    """Pure 115 arbitration with distinct invented distances in points."""
    rules = _definitions()
    votes = {m: rules["Decision"](side, distance / 100000, "invented", {})
             for m, (side, distance) in zip(rules["MEMBERS"], members, strict=True)}
    return rules["arbitrate"](policy, votes)


def engine(policy, profile="base", evaluation_start_ms=0):
    """One original stand-alone account. Votes alone inherit 113 economics."""
    rules = _definitions()
    if policy in rules["RULES"]:
        config = rules["Config"](**rules["scenarios"]()[profile]["config"])
        sim = rules["_CombinationTicks"](config, rule=policy)
        sim.evaluation_start_msc = evaluation_start_ms
        return sim
    if policy in rules["PARENTS"]:
        cls = rules["Experiment030Simulator"]
    elif policy in ("C05", "C06"):
        cls = rules["Experiment028Simulator"]
    else:
        cls = rules["ExecutableEquityResearchTickSimulator"]
    return cls(c00._config(profile), candidate=policy, evaluation_start_ms=evaluation_start_ms)


@cache
def _replay(profile):
    return SimpleNamespace(_manifest={"scenarios": _definitions()["scenarios"]()}, scenario=profile)


def _raw(quote, sequence):
    return dict(sequence=sequence, receipt_msc=quote.receipt_ms, source_msc=quote.source_ms,
                bid=quote.bid / 100000, ask=quote.ask / 100000)


def step(sim, quote, profile="base", sequence=None, *, previous=None):
    """Zero-based ticks. Preserve the original 113 clock and spread transform."""
    if not hasattr(sim, "rule"):
        return c00.step(sim, quote, sequence=sequence)
    if (type(quote) is not Quote or quote.symbol != "EURUSD" or not quote.tradeable
            or quote.source_error_ms):
        raise ValueError("native tick requires a single known EURUSD quote")
    if sequence is None:
        sequence = 0 if sim.last_tick is None else sim.last_tick["sequence"] + 1
    rules = _definitions()
    # The simulator only stores the costed quote. Validate the raw source
    # against its original predecessor before applying the receipt clock.
    prior = _raw(previous, sequence - 1) if previous else None
    event = rules["_event"](_raw(quote, sequence), prior, check_order=sequence == 0 or prior is not None)
    return sim.step_tick(rules["_tick"](_replay(profile), event))


def restore(sim):
    if hasattr(sim, "rule"):
        return type(sim).restore(sim.checkpoint(), sim.config, rule=sim.rule,
                                 evaluation_start_msc=sim.evaluation_start_msc)
    return type(sim).restore(sim.checkpoint(), sim.config, candidate=sim.candidate,
                             evaluation_start_ms=sim.evaluation_start_ms)
