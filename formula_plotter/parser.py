from __future__ import annotations

import numpy as np
import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

x, y = sp.symbols("x y", real=True)
TRANSFORMS = standard_transformations + (convert_xor, implicit_multiplication_application)
LOCALS = {"x": x, "y": y, "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
          "exp": sp.exp, "log": sp.log, "ln": sp.log, "sqrt": sp.sqrt,
          "abs": sp.Abs, "Abs": sp.Abs, "pi": sp.pi, "e": sp.E}


class FormulaError(ValueError):
    pass


class FormulaParser:
    """Safely converts common y=f(x) and implicit equations to NumPy callables."""

    def parse(self, text: str) -> list[tuple[str, object]]:
        try:
            raw = text.strip().replace("−", "-")
            if not raw:
                raise FormulaError("数式が空です")
            if "=" in raw:
                left, right = raw.split("=", 1)
                lhs, rhs = self._expr(left), self._expr(right)
                if lhs == y and y not in rhs.free_symbols:
                    expressions = [rhs]
                else:
                    expressions = sp.solve(sp.Eq(lhs, rhs), y)
                    if not expressions:
                        raise FormulaError("yについて解けない数式です")
            else:
                expressions = [self._expr(raw)]
            result = []
            for expr in expressions:
                if y in expr.free_symbols:
                    raise FormulaError("yについて解けない数式です")
                result.append((str(expr), sp.lambdify(x, expr, modules=["numpy"])))
            return result
        except FormulaError:
            raise
        except Exception as exc:
            raise FormulaError(f"数式を確認してください: {text}") from exc

    def evaluate(self, text: str, values: np.ndarray) -> list[np.ndarray]:
        output = []
        for _, function in self.parse(text):
            with np.errstate(all="ignore"):
                calculated = np.asarray(function(values), dtype=float)
            if calculated.ndim == 0:
                calculated = np.full_like(values, calculated.item())
            calculated[~np.isfinite(calculated)] = np.nan
            output.append(calculated)
        return output

    @staticmethod
    def _expr(value: str) -> sp.Expr:
        return parse_expr(value.strip(), local_dict=LOCALS, transformations=TRANSFORMS,
                          global_dict={"Integer": sp.Integer, "Float": sp.Float,
                                       "Rational": sp.Rational, "Symbol": sp.Symbol}, evaluate=True)
