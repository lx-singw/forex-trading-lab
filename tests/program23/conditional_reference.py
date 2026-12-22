"""S26 test-only projections from frozen definitions. No archive data or study runner."""

from __future__ import annotations

import ast
from functools import cache
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from types import MappingProxyType


BASE = "343f1a0ba6d7b2fafca901af1c6067751e9ae99a"
ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "docs/strategy-program/s26/sources.sha256"
PINS = MappingProxyType({name: stamp for stamp, name in
                         (s.split("  ") for s in MANIFEST.read_text().splitlines())})


@cache
def source(path: str) -> str:
    """Only a committed, hash-bound definition may be read."""
    if path not in PINS:
        raise ValueError("unbound-definition")
    raw = subprocess.check_output(
        ["git", "--no-replace-objects", "cat-file", "blob", BASE + ":" + path],
        cwd=ROOT, env={**os.environ, "GIT_NO_LAZY_FETCH": "1"})
    if sha256(raw).hexdigest() != PINS[path]:
        raise AssertionError("changed definition " + path)
    return raw.decode("utf-8")


def config(name: str):
    return json.loads(source("config/" + name + ".json"))


def definitions(module: str, names: tuple[str, ...], **env) -> dict:
    """Compile named calculations in isolation. No module imports or top-level setup."""
    path = "src/forex_demo_lab/" + module + ".py"
    table = {}
    for node in ast.parse(source(path), filename=path).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            table[node.name] = node
            if isinstance(node, ast.ClassDef):
                for method in node.body:
                    if isinstance(method, ast.FunctionDef):
                        table[node.name + "." + method.name] = method
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            for target in node.targets if isinstance(node, ast.Assign) else (node.target,):
                table[ast.unparse(target)] = node
                for leaf in ast.walk(target):
                    if isinstance(leaf, ast.Name) and isinstance(leaf.ctx, ast.Store):
                        table[leaf.id] = node
    body = list(dict.fromkeys(table[name] for name in names))
    tree = ast.Module(body=body, type_ignores=[])
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            raise AssertionError("imports forbidden in projection")
        if isinstance(node, ast.Call):
            call = getattr(node.func, "id", "") or getattr(node.func, "attr", "")
            if call in {"open", "exec", "eval", "__import__", "connect", "order_send",
                        "system", "popen", "read_bytes", "read_text", "write_bytes", "write_text"}:
                raise AssertionError("external capability in projection")
    namespace = dict(env, __name__=__name__)
    exec(compile(tree, BASE + ":" + path, "exec"), namespace)
    for name in names:
        if "." in name and isinstance(table[name], ast.FunctionDef):
            namespace[name] = namespace[table[name].name]
    return namespace
