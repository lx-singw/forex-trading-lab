"""A single in-memory demonstration, separate from the existing lab CLI."""

from dataclasses import asdict
import json
import sys

from .events import InputError
from .runs import manifest, replay


def main() -> int:
    if sys.argv[1:] != ["invented"]:
        print("Only the built-in invented demonstration is available.", file=sys.stderr)
        return 2
    try:
        result = replay(manifest())
    except InputError as problem:
        print("Replay blocked:", problem.code, file=sys.stderr)
        return 1
    print(json.dumps(asdict(result), sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
