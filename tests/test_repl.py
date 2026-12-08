"""Проверки общего поведения REPL."""
import unittest

from src.shell import Shell


class ReplTests(unittest.TestCase):
    def test_exit(self):
        shell = Shell()
        shell.execute("   ")
        with self.assertRaises(ValueError):
            shell.execute("exit now")
        shell.execute("exit")
        self.assertFalse(shell.running)

    def test_unknown(self):
        with self.assertRaisesRegex(ValueError, "неизвестная"):
            Shell().execute("missing")
