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
    dataset = sub.add_parser("dataset").add_subparsers(dest="dataset_command", required=True)
    for command in ("inspect","import"):
        d=dataset.add_parser(command)
        d.add_argument("csv",type=Path)
        d.add_argument("--schema",type=Path,required=True)
        if command=="import":
            d.add_argument("--output",type=Path,required=True)
    server=sub.add_parser("serve")
    server.add_argument("--root",default=".aethereconomics")
    server.add_argument("--port",type=int,default=8765)
    server.add_argument("--workers",type=int,default=2)
    sub.add_parser("gallery")
    exp = sub.add_parser("export")
    exp.add_argument("result", type=Path)
    exp.add_argument("directory", type=Path)
    bun=sub.add_parser("bundle")
    bun.add_argument("result",type=Path)
    bun.add_argument("output",type=Path)
    bun.add_argument("--raw-root",type=Path)
    rep=sub.add_parser("replay")
    rep.add_argument("bundle",type=Path)
    anim=sub.add_parser("animate")
    anim.add_argument("result",type=Path)
    anim.add_argument("output",type=Path)
    anim.add_argument("--fps",type=int,default=12)
    anim.add_argument("--max-frames",type=int,default=120)
    args = parser.parse_args(argv)
    exit_code = 0
    try:
        if args.command=="serve":
            from .workbench import serve
            serve(args.root,args.port,args.workers)
            return 0
        elif args.command=="bundle":
            from .bundles import create_bundle
            value=create_bundle(load_result(args.result),args.output,args.raw_root)
        elif args.command=="replay":
            from .bundles import replay_bundle
            value=replay_bundle(args.bundle)
            exit_code=0 if value["semantic_match"] else 2
        elif args.command=="animate":
            from .animation import animate
            value=animate(load_result(args.result),args.output,args.fps,args.max_frames)
        elif args.command=="export":
            from .exports import export_result
            value=export_result(load_result(args.result), args.directory)
        elif args.command=="gallery":
            from .gallery import gallery
            value=gallery()
        elif args.command == "doctor":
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
        elif args.command=="dataset":
            from .data import import_csv, inspect
            from .project import read_bounded
            from .contracts import parse_json
            data=import_csv(read_bounded(args.csv),parse_json(read_bounded(args.schema)))
            if args.dataset_command=="import":
                atomic_write(args.output,canonical(data))
            value=inspect(data)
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
