import gc

import time
from channels import Channel, producer_consumer_driver
from lexer import tokenize
from parameters import Cell, assign_through, evaluate
from parser import Assignment, ConstDeclaration, Declaration, parse
from gc_heap import GCHeap, HeapNode
from symtable import check_program

# Adjust these imports if your GCHeap or channel class lives in another module:
# from gc_heap import GCHeap
# from channels import Channel

SAMPLE_PROGRAM = "\n".join(
    [
        "const BASE = 7;",
        "const SCALE = 3;",
        "let acc = BASE * SCALE;",
        *[f"let v{i} = acc + {i} * BASE - ({i} / 2);" for i in range(1, 121)],
        "let final_val = v120 + v119 * SCALE;",
    ]
)


def measure_pipeline(source: str, iterations: int = 200) -> dict[str, float]:
    lex_total = 0.0
    parse_total = 0.0
    eval_total = 0.0

    for _ in range(iterations):
        t0 = time.perf_counter()
        tokens = tokenize(source)
        t1 = time.perf_counter()
        tree = parse(tokens)
        t2 = time.perf_counter()

        check_program(tree)
        env: dict[str, Cell] = {}

        class EnvAdapter:
            def resolve(self, name: str) -> Cell:
                return env[name]

        adapter = EnvAdapter()
        for stmt in tree.statements:
            val = evaluate(stmt.expr, adapter)
            if isinstance(stmt, ConstDeclaration):
                cell = Cell(val)
                setattr(cell, "is_const", True)
                env[stmt.name] = cell
            elif isinstance(stmt, Declaration):
                env[stmt.name] = Cell(val)
            elif isinstance(stmt, Assignment):
                assign_through(adapter, stmt.name, val)

        t3 = time.perf_counter()

        lex_total += t1 - t0
        parse_total += t2 - t1
        eval_total += t3 - t2

    return {
        "lex_ms_per_run": (lex_total / iterations) * 1000,
        "parse_ms_per_run": (parse_total / iterations) * 1000,
        "eval_ms_per_run": (eval_total / iterations) * 1000,
    }


def measure_gc(count: int = 500) -> None:
    heap = GCHeap()
    handles = [heap.allocate(HeapNode(index=i, payload=f"item_{i}")) for i in range(count)]
    peak_live = heap.live_count()

    # Release all handles
    for h in handles:
        heap.decref(h)
    after_release_live = heap.live_count()

    # Example cycle check: two nodes referencing each other's handles
    n1 = HeapNode()
    n2 = HeapNode()
    h1 = heap.allocate(n1)
    h2 = heap.allocate(n2)
    n1.fields["peer"] = h2
    n2.fields["peer"] = h1
    heap.incref(h2)
    heap.incref(h1)

    heap.decref(h1)  # refcount 2 -> 1 (still alive due to cycle/ref)
    cyclic_live = heap.live_count()
    heap.decref(h2)  # refcount 2 -> 1
    heap.decref(h1)  # refcount 1 -> 0 -> cascades to h2 (1 -> 0)
    heap.decref(h2)  # already freed if cascaded
    final_live = heap.live_count()

    print(f"Peak live_count: {peak_live}")
    print(f"Live count after releasing {count} handles: {after_release_live}")
    print(f"Live count during cycle: {cyclic_live} -> after cleanup: {final_live}")


def measure_channel(msg_count: int = 10_000, capacity: int = 256, num_consumers: int = 2) -> None:
    heap = GCHeap()
    ch = Channel(capacity=capacity, heap=heap)
    values = [f"msg_{i}" for i in range(msg_count)]

    t0 = time.perf_counter()
    delivered = producer_consumer_driver(heap, values, ch, num_consumers=num_consumers)
    elapsed = time.perf_counter() - t0

    throughput = len(delivered) / elapsed if elapsed > 0 else float("inf")
    print(
        f"Channel throughput: {throughput:,.0f} msgs/sec "
        f"({len(delivered)} msgs in {elapsed * 1000:.2f} ms, live_count={heap.live_count()})"
    )


def main() -> int:
    timings = measure_pipeline(SAMPLE_PROGRAM, iterations=200)
    print(f"Lexing:     {timings['lex_ms_per_run']:.4f} ms / run")
    print(f"Parsing:    {timings['parse_ms_per_run']:.4f} ms / run")
    print(f"Evaluation: {timings['eval_ms_per_run']:.4f} ms / run")
    measure_gc()
    measure_channel()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())