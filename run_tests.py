"""Lightweight pytest-substitute used in environments without pytest installed."""

from __future__ import annotations

import importlib
import sys
import traceback
import types
from contextlib import contextmanager
from pathlib import Path


class _Approx:
    def __init__(self, expected, rel=None, abs=None):
        self.expected = expected
        self.rel = rel
        self.abs_ = abs

    def _tol(self, expected_val):
        rel = self.rel if self.rel is not None else 1e-6
        abs_ = self.abs_ if self.abs_ is not None else 1e-12
        return max(abs_, rel * abs(expected_val))

    def __eq__(self, actual):
        try:
            import numpy as np
            if hasattr(self.expected, "__iter__"):
                exp = np.asarray(self.expected, dtype=complex)
                act = np.asarray(actual, dtype=complex)
                if exp.shape != act.shape:
                    return False
                return bool(np.all(np.abs(exp - act)
                                   <= np.maximum(self._tol(0.0),
                                                 (self.rel or 1e-6) * np.abs(exp))))
        except ImportError:
            pass
        try:
            return abs(self.expected - actual) <= self._tol(self.expected)
        except TypeError:
            return False

    def __repr__(self):
        return f"approx({self.expected!r}, rel={self.rel}, abs={self.abs_})"


@contextmanager
def _raises(exc):
    try:
        yield
    except exc:
        return
    raise AssertionError(f"Did not raise {exc.__name__}")


pytest_shim = types.ModuleType("pytest")
pytest_shim.approx = _Approx
pytest_shim.raises = _raises
sys.modules.setdefault("pytest", pytest_shim)


def main() -> int:
    here = Path(__file__).parent
    sys.path.insert(0, str(here))
    n_pass = n_fail = 0
    failures = []

    for test_file in sorted((here / "tests").glob("test_*.py")):
        modname = f"tests.{test_file.stem}"
        try:
            mod = importlib.import_module(modname)
        except Exception:
            failures.append((modname, "<import>", traceback.format_exc()))
            n_fail += 1
            continue
        for name in dir(mod):
            if not name.startswith("test_"):
                continue
            fn = getattr(mod, name)
            if not callable(fn):
                continue
            label = f"{modname}::{name}"
            try:
                fn()
            except Exception:
                failures.append((modname, name, traceback.format_exc()))
                print(f"FAIL  {label}")
                n_fail += 1
            else:
                print(f"ok    {label}")
                n_pass += 1

    print()
    print(f"{n_pass} passed, {n_fail} failed")
    if failures:
        print("\n----- failures -----")
        for mod, name, tb in failures:
            print(f"\n=== {mod}::{name} ===\n{tb}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
