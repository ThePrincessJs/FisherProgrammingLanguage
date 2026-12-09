import sys

from lexer import tokenize
from parameters import Cell, assign_through, evaluate
from parser import (
    Assignment,
    BinOp,
    ConstDeclaration,
    Declaration,
    Number,
    ParseError,
    Program,
    Variable,
    parse,
)
from symtable import SemanticError, check_program


def check(label: str, condition: bool, failures: list[str]) -> None:
    status = "PASS" if condition else "FAIL"
    print(f"  [{status}] {label}")
    if not condition:
        failures.append(label)


def assert_raises_parse_error(source: str, label: str, failures: list[str]) -> None:
    try:
        tokens = tokenize(source)
        parse(tokens)
        print(f"  [FAIL] {label} (did not raise ParseError)")
        failures.append(label)
    except ParseError:
        print(f"  [PASS] {label}")


def main() -> int:
    failures: list[str] = []

    print("Testing positive const parser cases...\n")

    # 1. Simple constant declaration
    prog1 = parse(tokenize("const MAX_GROUPS = 8;"))
    check(
        "parses simple const declaration",
        isinstance(prog1, Program)
        and len(prog1.statements) == 1
        and isinstance(prog1.statements[0], ConstDeclaration)
        and prog1.statements[0].name == "MAX_GROUPS"
        and isinstance(prog1.statements[0].expr, Number)
        and prog1.statements[0].expr.value == 8,
        failures,
    )

    # 2. Constant initialized with a compound arithmetic expression
    prog2 = parse(tokenize("const CAPACITY = (3 + 2) * 4;"))
    stmt2 = prog2.statements[0]
    check(
        "parses const with parenthesized/arithmetic expression",
        isinstance(stmt2, ConstDeclaration)
        and stmt2.name == "CAPACITY"
        and isinstance(stmt2.expr, BinOp)
        and stmt2.expr.op == "*",
        failures,
    )

    # 3. Mixed program with const, let, and assignment
    prog3 = parse(tokenize("const STEP = 5;\nlet count = 10;\ncount = count + STEP;"))
    check(
        "parses mixed const, let, and assignment statements",
        len(prog3.statements) == 3
        and isinstance(prog3.statements[0], ConstDeclaration)
        and isinstance(prog3.statements[1], Declaration)
        and isinstance(prog3.statements[2], Assignment),
        failures,
    )

    print("\nTesting negative const parser cases...\n")

    # 4. Missing '=' and expression
    assert_raises_parse_error("const BROKEN;", "rejects const missing '=' and value", failures)

    # 5. Missing trailing semicolon
    assert_raises_parse_error("const NO_SEMI = 42", "rejects const missing semicolon", failures)

    # 6. Missing expression after '='
    assert_raises_parse_error("const EMPTY_EXPR = ;", "rejects const missing expression after '='", failures)



    print("\nTesting evaluation of valid const program & reassignment rejection...\n")

    # 8. Evaluate a valid const program
    valid_src = "const BASE = 6;\nconst BONUS = 4;\nlet total = BASE * 2 + BONUS;"
    tree = parse(tokenize(valid_src))
    check_program(tree)

    

    env: dict[str, Cell] = {}

    class SimpleEnv:
        def resolve(self, name: str) -> Cell:
            if name not in env:
                raise NameError(name)
            return env[name]

    runtime_env = SimpleEnv()
    for stmt in tree.statements:
        val = evaluate(stmt.expr, runtime_env)
        if isinstance(stmt, ConstDeclaration):
            cell = Cell(val)
            cell.is_const = True
            env[stmt.name] = cell
        elif isinstance(stmt, Declaration):
            cell = Cell(val)
            cell.is_const = False
            env[stmt.name] = cell
        elif isinstance(stmt, Assignment):
            assign_through(runtime_env, stmt.name, val)

    check(
        "evaluates valid const program accurately",
        "BASE" in env
        and env["BASE"].value == 6
        and getattr(env["BASE"], "is_const", False) is True
        and "total" in env
        and env["total"].value == 16,
        failures,
    )

    rejected = False
    try:
        assign_through(runtime_env, "BASE", 99)
    except Exception:
        rejected = True
    check("rejects mutating a const Cell at runtime", rejected, failures)

    print()
    if failures:
        print(f"{len(failures)} test(s) failed.")
        return 1

    print("EXTENDED_PARSER_VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())