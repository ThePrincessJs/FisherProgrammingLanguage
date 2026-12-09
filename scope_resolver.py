"""
PA 5: The Scope Resolver -- starter.

Complete resolve_name below. See the assignment, Part B,
for the full requirements.
"""

from typing import List

from symtable import Environment, SemanticError


def resolve_name(
    name: str,
    current_env: Environment,
    call_stack: List[Environment],
    mode: str,
) -> int:
    """
    Return the declaration line `name` resolves to.

    mode == "static": climb current_env.parent links (ignore call_stack).
    mode == "dynamic": search call_stack from most-recent (index -1)
        to oldest (index 0), checking each caller's OWN locally-defined
        names only (not their parents), falling back to the global
        (outermost lexical) environment if not found on the stack.
    Any other mode raises ValueError. Raise SemanticError if `name`
    cannot be resolved under the requested mode.
    """
    # TODO
    #Just some error catching code
    if mode not in ("static", "dynamic"):
        raise ValueError(f"Invalid mode '{mode}'. Try again with 'static' or 'dynamic'.")

    # 2. Static Mode (Lexical Scope)
    if mode == "static":
        # Environment.resolve already handles searching locally and climbing parent links!
        return current_env.resolve(name)

    # 3. Dynamic Mode (Call-Stack Scope)
    for caller_env in reversed(call_stack):
        # Look directly inside caller_env._names for local bindings
        if name in caller_env._names:
            return caller_env._names[name]

    #Check the global environment if not found in caller function
    global_env = current_env
    while global_env.parent is not None:
        global_env = global_env.parent

    if name in global_env._names:
        return global_env._names[name]

    # Raise SemanticError if the variable is completely unresolvable
    raise SemanticError(f"Name '{name}' not found in dynamic call-stack scope.")
