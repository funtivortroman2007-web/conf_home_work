import argparse
import sys

from src.config_parser import ConfigError, parse
from src.yaml_writer import to_yaml


def _argument_parser():
    parser = argparse.ArgumentParser(
        description="Translate the educational configuration language to YAML."
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="path to the YAML output file",
    )
    return parser


def main(argv=None):
    arguments = _argument_parser().parse_args(argv)
    try:
        result = to_yaml(parse(sys.stdin.read()))
        with open(arguments.output, "w", encoding="utf-8") as output_file:
            output_file.write(result)
    except (ConfigError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
