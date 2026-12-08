"""Запуск CLI, обработка параметров и стартового сценария."""

import argparse
from pathlib import Path
import sys

from .shell import Shell
from .vfs import Vfs


def options():
    parser = argparse.ArgumentParser(description="Эмулятор UNIX-оболочки")
    parser.add_argument("--vfs", type=Path, default=Path("examples/demo.csv"))
    parser.add_argument("--prompt", default="$")
    parser.add_argument("--script", type=Path)
    return parser.parse_args()


def script(shell, path):
    with path.open(encoding="utf-8") as lines:
        for number, line in enumerate(lines, start=1):
            print(shell.invitation() + line.rstrip("\r\n"), flush=True)
            try:
                shell.execute(line)
            except ValueError as error:
                raise ValueError(f"{path}:{number}: {error}") from error
            if not shell.running:
                break


def main():
    args = options()
    print(f"vfs={args.vfs} prompt={args.prompt!r} script={args.script}",
          flush=True)
    try:
        shell = Shell(args.vfs.name, args.prompt)
        shell.fs = Vfs.load(args.vfs)
        if args.script:
            script(shell, args.script)
        if shell.running:
            shell.repl()
    except (ValueError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
