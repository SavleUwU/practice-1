"""Изменения узлов только в оперативной памяти."""

from datetime import datetime
import posixpath

from .vfs import Entry


def touch(shell, args):
    if not args:
        raise ValueError("Использование: touch путь [путь ...]")
    for arg in args:
        path = shell.path(arg)
        shell.fs.require_dir(posixpath.dirname(path))
        now = datetime.now().astimezone()
        if path in shell.fs.nodes:
            shell.fs.nodes[path].modified = now
        else:
            shell.fs.nodes[path] = Entry(b"", now)


def cp(shell, args):
    if len(args) != len(("источник", "назначение")):
        raise ValueError("Использование: cp файл назначение")
    source, target = map(shell.path, args)
    entry = shell.fs.get(source)
    if entry.directory:
        raise ValueError(f"{source}: cp ожидает файл")
    nodes = shell.fs.nodes
    if target in nodes and nodes[target].directory:
        target = posixpath.join(target, posixpath.basename(source))
    shell.fs.require_dir(posixpath.dirname(target))
    if source == target:
        raise ValueError("cp: источник совпадает с назначением")
    if target in nodes and nodes[target].directory:
        raise ValueError(f"{target}: невозможно заменить каталог файлом")
    nodes[target] = Entry(entry.data, datetime.now().astimezone())
