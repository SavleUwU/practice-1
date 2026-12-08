"""Диалог с пользователем и диспетчер команд."""

import sys

from .commands import COMMANDS
from .write import cp, touch


COMMANDS = {**COMMANDS, "cp": cp, "touch": touch}


class Shell:
    """Состояние одного сеанса эмулятора."""

    def __init__(self, name="demo", prompt="$"):
        self.name = name
        self.prompt = prompt
        self.cwd = "/"
        self.running = True

    def path(self, value):
        return self.fs.resolve(self.cwd, value)

    def invitation(self):
        return f"{self.name}:{self.cwd} {self.prompt} "

    def execute(self, line):
        words = line.split()
        if not words:
            return
        command, *args = words
        if command == "exit":
            if args:
                raise ValueError("exit: лишние аргументы")
            self.running = False
        elif command in COMMANDS:
            COMMANDS[command](self, args)
        else:
            raise ValueError(f"{command}: неизвестная команда")

    def repl(self):
        while self.running:
            try:
                line = input(self.invitation())
                self.execute(line)
            except ValueError as error:
                print(f"Ошибка: {error}", file=sys.stderr)
            except EOFError:
                break
