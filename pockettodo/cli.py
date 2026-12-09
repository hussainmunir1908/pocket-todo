import argparse
import sys

from . import store


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pockettodo")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="add a task")
    add.add_argument("title")

    done = sub.add_parser("done", help="mark a task as done")
    done.add_argument("id", type=int)

    sub.add_parser("list", help="list tasks")
    sub.add_parser("export", help="export tasks as CSV")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "add":
        item = store.add(args.title)
        print(f"added {item['id']}: {item['title']}")
    elif args.command == "done":
        try:
            item = store.complete(args.id)
        except KeyError:
            print(f"no task with id {args.id}", file=sys.stderr)
            return 1
        print(f"done {item['id']}: {item['title']}")
    elif args.command == "list":
        for item in store.load():
            mark = "x" if item["done"] else " "
            print(f"[{mark}] {item['id']} {item['title']}")
    elif args.command == "export":
        print(store.export_csv(), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
