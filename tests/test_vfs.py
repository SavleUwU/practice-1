"""Проверка образов, команд и остановки сценария при ошибке."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from src.cli import script
from src.shell import Shell
from src.vfs import Vfs


class VfsTests(unittest.TestCase):
    def setUp(self):
        self.path = Path("examples/demo.csv")
        self.shell = Shell()
        self.shell.fs = Vfs.load(self.path)

    def call(self, cmd):
        out = StringIO()
        with redirect_stdout(out):
            self.shell.execute(cmd)
        return out.getvalue().splitlines()

    def test_navigation(self):
        self.call("cd docs/course/lab")
        self.assertEqual(self.call("ls"), ["notes.txt"])
        self.assertEqual(self.call("find / -name *.bin"), ["/photo.bin"])
        self.call("cd ../../../../../")
        self.assertEqual(self.shell.cwd, "/")
        self.assertTrue(self.call("date"))
        with self.assertRaises(ValueError):
            self.call("cd photo.bin")

    def test_changes(self):
        original = self.path.read_bytes()
        self.call("cp photo.bin docs")
        self.call("touch /docs/photo.bin")
        self.call("touch new")
        self.call("cp docs/photo.bin new")
        self.assertEqual(self.shell.fs.get("/new").data, bytes([0, 255]))
        self.assertEqual(self.path.read_bytes(), original)
        self.assertNotIn("/new", Vfs.load(self.path).nodes)
        for cmd in ("cp new new", "touch nowhere/f", "cp docs new"):
            with self.subTest(cmd=cmd), self.assertRaises(ValueError):
                self.call(cmd)

    def test_script_stops(self):
        with redirect_stdout(StringIO()) as out, self.assertRaises(ValueError):
            script(self.shell, Path("examples/error.cmd"))
        self.assertNotIn(" ls", out.getvalue())

    def test_invalid_images(self):
        rows = ["/q/a,file,", "/a,file,***", "/a,dir,\n/a,dir,", "a,dir,"]
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "bad.csv"
            for row in rows:
                p.write_text("path,type,data\n" + row, encoding="utf-8")
                with self.subTest(row=row), self.assertRaises(ValueError):
                    Vfs.load(p)
