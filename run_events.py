import sys
from pathlib import Path
from typing import Optional

from lexer import tokenize
from parser import Assignment, Declaration, ConstDeclaration, parse
from parameters import Cell, assign_through, evaluate
from symtable import check_program


class RuntimeEnv:
    def __init__(self, parent: Optional["RuntimeEnv"] = None) -> None:
        self.parent = parent
        self.bindings: dict[str, Cell] = {}

    def define(self, name: str, cell: Cell) -> None:
        if name in self.bindings:
            raise RuntimeError(f"Duplicate runtime binding for '{name}'")
        self.bindings[name] = cell

    def lookup_cell(self, name: str) -> Cell:
        if name in self.bindings:
            return self.bindings[name]
        if self.parent is not None:
            return self.parent.lookup_cell(name)
        raise NameError(f"Unbound runtime variable '{name}'")
    
    def resolve(self, name: str) -> Cell:
        if name in self.bindings:
            return self.bindings[name]
        if self.parent is not None:
            return self.parent.resolve(name)
        raise NameError(f"Unbound runtime variable '{name}'")


def run(source: str) -> RuntimeEnv:
    tokens = tokenize(source)
    #print(tokenize(source))
    tree = parse(tokens)
    check_program(tree)

    runtime = RuntimeEnv()
    for stmt in tree.statements:
        if not isinstance(stmt, (Declaration, ConstDeclaration, Assignment)):
            raise TypeError(f"Unsupported statement: {type(stmt).__name__}")

        value = evaluate(stmt.expr, runtime)
        if isinstance(stmt, Declaration):
            runtime.define(stmt.name, Cell(value))
        elif isinstance(stmt, ConstDeclaration):
            cell = Cell(value)
            setattr(cell, "is_const", True)
            runtime.define(stmt.name, cell)
        elif isinstance(stmt, Assignment):
            target = runtime.resolve(stmt.name)
            if getattr(target, "is_const", False):
                raise RuntimeError(f"Cannot reassign constant '{stmt.name}'")
            assign_through(runtime, stmt.name, value)

    return runtime


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python run_event.py <path-to-source>", file=sys.stderr)
        return 1

    source_path = Path(sys.argv[1])
    try:
        source = source_path.read_text(encoding="utf-8")
        runtime = run(source)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if "attendees" in runtime.bindings:
        cell = runtime.bindings["attendees"]
        val = getattr(cell, "value", cell)
        print(f"attendees = {val}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())