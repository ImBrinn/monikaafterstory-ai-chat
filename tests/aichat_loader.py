"""Loads the pure-Python block of aichat_core.rpy exactly as Ren'Py 6.99 compiles it."""
from __future__ import print_function

import __future__
import io
import os
import textwrap
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SUBMOD_DIR = os.path.join(ROOT, "game", "Submods", "Monika AI Chat")
CORE_PATH = os.path.join(SUBMOD_DIR, "aichat_core.rpy")

BEGIN_MARKER = "# aichat-core:begin"
END_MARKER = "# aichat-core:end"

# renpy/python.py:513-517 (new_compile_flags) in Ren'Py 6.99.12.4.
RENPY_COMPILE_FLAGS = (
    __future__.nested_scopes.compiler_flag
    | __future__.with_statement.compiler_flag
    | __future__.absolute_import.compiler_flag
    | __future__.print_function.compiler_flag
    | __future__.unicode_literals.compiler_flag
)


class RevertableDict(dict):
    pass


class RevertableList(list):
    pass


class RevertableSet(set):
    pass


class RevertableObject(object):
    pass


STORE_BUILTINS = {
    "dict": RevertableDict,
    "list": RevertableList,
    "set": RevertableSet,
    "object": RevertableObject,
}


def load_core(path=CORE_PATH):
    with io.open(path, encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    begin = next(i for i, line in enumerate(lines) if line.strip() == BEGIN_MARKER)
    end = next(i for i, line in enumerate(lines) if line.strip() == END_MARKER)
    source = textwrap.dedent(u"\n".join(lines[begin + 1:end]))
    # Pad so traceback line numbers match the .rpy file.
    source = u"\n" * (begin + 1) + source + u"\n"
    module = types.ModuleType("aichat_core")
    module.__file__ = path
    # Like renpy/minstore.py:29-39, the store's dict/list/set/object are subclasses,
    # so `isinstance(json_value, dict)` is False in-game. Mirror that here.
    module.__dict__.update(STORE_BUILTINS)
    code = compile(source, path, "exec", RENPY_COMPILE_FLAGS, True)
    exec(code, module.__dict__)
    return module
