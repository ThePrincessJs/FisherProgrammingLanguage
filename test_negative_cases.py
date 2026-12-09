import subprocess
import sys
from pathlib import Path

from lexer import LexError, tokenize
from parser import ParseError, parse
from symtable import SemanticError, check_program


def run_cli(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "run_event.py", *args],
        capture_output=True,
        text=True,
    )


def assert_front_end_rejects(source: str, expected_exc, label: str) -> None:
    try:
        tokens = tokenize(source)
        tree = parse(tokens)
        check_program(tree)
    except expected_exc:
        print(f"  [PASS] {label}")
        return
    raise AssertionError(f"Expected {expected_exc.__name__} for: {label}")


def assert_cli_fails(path_str: str, label: str) -> None:
    proc = run_cli([path_str])
    if proc.returncode == 0:
        raise AssertionError(f"Expected nonzero exit code for {label} ({path_str})")
    print(f"  [PASS] {label} (exit={proc.returncode})")


def main() -> int:
    # 1. Invalid tokens & malformed grammar
    assert_front_end_rejects("let x = @;", LexError, "invalid token '@'")
    assert_front_end_rejects("let x = 5", ParseError, "missing semicolon")
    assert_front_end_rejects("let x = (1 + 2;", ParseError, "unmatched parenthesis")

    # 2. Undeclared name & duplicate declaration
    assert_front_end_rejects("let y = missing + 1;", SemanticError, "undeclared variable")
    assert_front_end_rejects("let x = 1;\nlet x = 2;", SemanticError, "duplicate declaration")

    # 3. Malformed const programs (at least two)
    assert_front_end_rejects("const C = 10;\nC = 20;", SemanticError, "reassigning const")
    assert_front_end_rejects("const C;", ParseError, "const missing initializer")

    # 4. Prepped CLI negative files (update paths to match your examples/)
    for sample in [
        "examples/bad_token.txt",
        "examples/bad_syntax.txt",
        "examples/bad_name.txt",
        "examples/zero_divide.txt",
        "examples/bad_const.txt",
    ]:
        if Path(sample).exists():
            assert_cli_fails(sample, f"CLI rejects {sample}")

    # 5. Positive CLI sanity check
    if Path("examples/events.txt").exists():
        ok_proc = run_cli(["examples/event.txt"])
        if ok_proc.returncode != 0:
            raise AssertionError(f"Expected exit 0 for examples/event.txt, got {ok_proc.returncode}\n{ok_proc.stderr}")
        print("  [PASS] CLI accepts examples/event.txt (exit=0)")

    print("NEGATIVE_CASES_VERIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())