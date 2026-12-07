"""Machine-readable command line interface."""
import argparse
import sys
from pathlib import Path

from .contracts import canonical, Status
from .engine import doctor, model_catalog, run, validate, compare
from .project import load_project, load_result, atomic_write


def main(argv=None):
    parser = argparse.ArgumentParser(prog="aethereconomics")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    sub.add_parser("models")
    for command in ("validate", "run"):
        p = sub.add_parser(command)
        p.add_argument("project", type=Path)
        if command == "run":
            p.add_argument("--output", type=Path)
    p = sub.add_parser("compare")
    p.add_argument("baseline", type=Path)
    p.add_argument("alternative", type=Path)
    p.add_argument("metric")
    args = parser.parse_args(argv)
    exit_code = 0
    try:
        if args.command == "doctor":
            value = doctor()
            exit_code = int(bool(value["missing"]) or not value["target_python"])
        elif args.command == "models":
            value = model_catalog()
        elif args.command == "validate":
            project, _, _ = validate(load_project(args.project))
            value = {"valid": True, "model": project.model_id}
        elif args.command == "run":
            value = run(load_project(args.project))
            exit_code = 0 if value.status == Status.OK else 2
            if args.output:
                atomic_write(args.output, canonical(value))
        else:
            value = compare(load_result(args.baseline), load_result(args.alternative),
                            args.metric)
        sys.stdout.write(canonical(value).decode() + "\n")
        return exit_code
    except (ValueError, OSError) as exc:
        sys.stderr.write(canonical({"error": str(exc)}).decode() + "\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
