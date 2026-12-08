"""CSV-образ и независимая копия файловой системы в памяти."""

import base64
import csv
from dataclasses import dataclass
from datetime import datetime
import posixpath


@dataclass
class Entry:
    data: bytes | None
    modified: datetime

    @property
    def directory(self):
        return self.data is None


class Vfs:
    def __init__(self):
        self.nodes = {"/": Entry(None, datetime.now().astimezone())}

    @classmethod
    def load(cls, path):
        fs = cls()
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = csv.DictReader(stream, strict=True)
            try:
                if rows.fieldnames != ["path", "type", "data"]:
                    raise ValueError("CSV: ожидаются столбцы path,type,data")
                for row in rows:
                    fs.add_row(row)
            except (csv.Error, ValueError) as error:
                raise ValueError(f"{path}:{rows.line_num}: {error}") from error
        for key in fs.nodes:
            fs.require_dir(posixpath.dirname(key))
        return fs

    def add_row(self, row):
        path, kind, data = (row[k] for k in ("path", "type", "data"))
        if None in row or None in (path, kind, data):
            raise ValueError("CSV: неверное число полей")
        if not path.startswith("/") or self.resolve("/", path) != path:
            raise ValueError(f"{path}: требуется абсолютный нормальный путь")
        if path in self.nodes:
            raise ValueError(f"{path}: повтор пути")
        if kind == "dir" and not data:
            content = None
        elif kind == "file":
            content = base64.b64decode(data, validate=True)
        else:
            raise ValueError(f"{path}: неверные тип или данные")
        self.nodes[path] = Entry(content, datetime.now().astimezone())

    def resolve(self, cwd, path):
        return "/" + posixpath.normpath(posixpath.join(cwd, path)).lstrip("/")

    def get(self, path):
        if path not in self.nodes:
            raise ValueError(f"{path}: не найден")
        return self.nodes[path]

    def require_dir(self, path):
        if not self.get(path).directory:
            raise ValueError(f"{path}: требуется каталог")
