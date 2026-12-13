"""Dependency-free test runner.

MAS's bundled Python 2.7.10 ships without unittest and only loads its stdlib
under -O (which strips assert), so checks use these helpers instead.
"""
from __future__ import print_function

import sys
import traceback


class CheckFailed(Exception):
    pass


def check(condition, message="check failed"):
    if not condition:
        raise CheckFailed(message)


def eq(actual, expected, message=""):
    if actual != expected:
        raise CheckFailed("{0!r} != {1!r} {2}".format(actual, expected, message).strip())


def contains(haystack, needle, message=""):
    if needle not in haystack:
        raise CheckFailed("{0!r} not in {1!r} {2}".format(needle, haystack, message).strip())


def not_contains(haystack, needle, message=""):
    if needle in haystack:
        raise CheckFailed("{0!r} unexpectedly in {1!r} {2}".format(needle, haystack, message).strip())


def raises(exc_type, func, *args, **kwargs):
    try:
        func(*args, **kwargs)
    except exc_type:
        return
    raise CheckFailed("{0} not raised".format(exc_type.__name__))


def collect(module):
    tests = []
    for name, value in vars(module).items():
        if name.startswith("test_") and callable(value):
            code = getattr(value, "__code__", None) or getattr(value, "func_code", None)
            tests.append((code.co_firstlineno if code else 0, name, value))
    tests.sort()
    return [(name, func) for _, name, func in tests]


def run_modules(modules):
    passed = failed = 0
    for module in modules:
        print("== {0}".format(module.__name__))
        for name, func in collect(module):
            try:
                func()
            except Exception:
                failed += 1
                print("FAIL {0}".format(name))
                traceback.print_exc()
            else:
                passed += 1
                print("ok   {0}".format(name))
    print("")
    print("Python {0}".format(sys.version.split()[0]))
    print("{0} passed, {1} failed".format(passed, failed))
    return 1 if failed else 0
