import argparse
import sys

from . import store


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pockettodo")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="add a task")
    add.add_argument("title")
    add.add_argument("--due", help="due date (YYYY-MM-DD)")

    done = sub.add_parser("done", help="mark a task as done")
    done.add_argument("id", type=int)

    list_parser = sub.add_parser("list", help="list tasks")
    list_parser.add_argument("--overdue", action="store_true", help="list only overdue tasks")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "add":
        try:
            item = store.add(args.title, due=args.due)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
        msg = f"added {item['id']}: {item['title']}"
        if item['due']:
            msg += f" (due {item['due']})"
        print(msg)
    elif args.command == "done":
        try:
            item = store.complete(args.id)
        except KeyError:
            print(f"no task with id {args.id}", file=sys.stderr)
            return 1
        print(f"done {item['id']}: {item['title']}")
    elif args.command == "list":
        for item in store.load():
            if args.overdue and not store.is_overdue(item):
                continue
            mark = "x" if item["done"] else " "
            due_str = f" (due {item['due']})" if item.get('due') else ""
            print(f"[{mark}] {item['id']} {item['title']}{due_str}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
