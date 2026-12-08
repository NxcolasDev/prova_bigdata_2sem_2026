import argparse
import sys
from pathlib import Path

from . import stages


SPARK_STAGES = {"wordcount", "rdd", "sql", "pipeline"}
STAGE_NAMES = (
    "wordcount", "stream", "nosql", "rdd", "sql", "ml",
    "nlp", "dw", "viz", "pipeline", "api",
)


def main():
    parser = argparse.ArgumentParser(prog="run.sh")
    commands = parser.add_subparsers(dest="stage", required=True)
    for name in STAGE_NAMES:
        command = commands.add_parser(name)
        command.add_argument("--input", required=True, type=Path)
        if name == "api":
            command.add_argument("--port", default=8000, type=int)
        else:
            command.add_argument("--output", required=True, type=Path)

    args = parser.parse_args()
    is_directory = args.stage in {"sql", "pipeline", "api"}
    if not (args.input.is_dir() if is_directory else args.input.is_file()):
        parser.error(f"entrada inválida para {args.stage}: {args.input}")
    try:
        if args.stage == "api":
            from .api import serve
            serve(args.input, args.port)
            return 0
        args.output.parent.mkdir(parents=True, exist_ok=True)
        run_stage = getattr(stages, args.stage)
        if args.stage in SPARK_STAGES:
            with stages.spark_session() as spark:
                run_stage(args.input, args.output, spark)
        else:
            run_stage(args.input, args.output)
    except KeyboardInterrupt:
        return 130
    except Exception as exc:
        print(f"{args.stage}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

