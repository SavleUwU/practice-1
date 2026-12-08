"""Команды эмулятора работают с путями и данными VFS."""

from datetime import datetime
from fnmatch import fnmatchcase
import posixpath


def arity(args, low, high, usage):
    if not low <= len(args) <= high:
        raise ValueError(f"Использование: {usage}")


def ls(shell, args):
    arity(args, 0, 1, "ls [путь]")
    path = shell.path(args[0]) if args else shell.cwd
    if not shell.fs.get(path).directory:
        print(posixpath.basename(path))
        return
    for item in sorted(shell.fs.nodes):
        if item != path and posixpath.dirname(item) == path:
            print(posixpath.basename(item))


def cd(shell, args):
    arity(args, 0, 1, "cd [каталог]")
    path = shell.path(args[0]) if args else "/"
    shell.fs.require_dir(path)
    shell.cwd = path


def date(shell, args):
    arity(args, 0, 0, "date")
    print(datetime.now().astimezone().isoformat(timespec="seconds"))


def find_options(shell, args):
    """Определить начальный путь и шаблон поиска."""
    usage = "find [путь] [-name шаблон]"
    rest = list(args)
    start = shell.cwd
    if rest and rest[0] != "-name":
        start = shell.path(rest.pop(0))
    if rest and (len(rest) != len(["-name", "шаблон"]) or rest[0] != "-name"):
        raise ValueError(f"Использование: {usage}")
    pattern = rest[-1] if rest else "*"
    return start, pattern


def find(shell, args):
    """Напечатать подходящие имена в поддереве VFS."""
    start, pattern = find_options(shell, args)
    shell.fs.get(start)
    prefix = start.rstrip("/") + "/"
    for path in sorted(shell.fs.nodes):
        if path == start or path.startswith(prefix):
            if fnmatchcase(posixpath.basename(path) or "/", pattern):
                print(path)


COMMANDS = {"ls": ls, "cd": cd, "date": date, "find": find}
