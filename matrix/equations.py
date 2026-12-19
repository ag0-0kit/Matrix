from __future__ import annotations

from .matrix import Matrix
from . import ansi as COLORS

class Equation:
    def __init__(self, coefficients: Matrix, constant_terms: Matrix):
        if coefficients.columns != coefficients.rows or coefficients.columns > 3: raise NotImplementedError
        if coefficients.rows != constant_terms.rows or constant_terms.columns != 1: raise TypeError("Constant terms must have a height of coefficient terms and a width of 1.")
        self._coefficients = coefficients.clone()
        self._constant_terms = constant_terms.clone()
        self._res = self.resolve_equation(coefficients, constant_terms)

    def __call__(self) -> tuple[float]: return self.resolve_equation(self.coefficients, self.constant_terms)
    
    def __getitem__(self, idx)  -> float:
        if type(idx) != int: raise TypeError("index type must be an integer.")
        if idx < 0 or len(self._res) <= idx: raise IndexError("results index is out of range.")
        return self._res[idx]

    def __str__(self):
        l = [max([len(str(abs(self._coefficients[__][_]))) for __ in range(self._coefficients.rows)]) for _ in range(self._coefficients.columns)]
        return "\n".join([(f"{" " if self._coefficients[_][0] > 0 else COLORS.red("-")} {COLORS.bold(COLORS.yellow(" "*(l[0]-len(str(abs(self._coefficients[_][0]))))+str(self._coefficients[_][0])))}{COLORS.cyan("x")}" if self._coefficients[_][0] != 0 else " "*(l[0]+4))+(((f" {COLORS.green("+") if self._coefficients[_][1] > 0 else COLORS.red("-")} {COLORS.bold(COLORS.yellow(" "*(l[1]-len(str(abs(self._coefficients[_][1]))))+str(abs(self._coefficients[_][1]))))}{COLORS.blue("y")}" if self._coefficients[_][1] != 0 else " "*(l[1]+4))) if self._constant_terms.rows >= 2 else "")+(((f" {COLORS.green("+") if self._coefficients[_][2] > 0 else COLORS.red("-")} {COLORS.bold(COLORS.yellow(" "*(l[2]-len(str(abs(self._coefficients[_][2]))))+str(abs(self._coefficients[_][2]))))}{COLORS.purple("z")}" if self._coefficients[_][2] != 0 else " "*(l[2]+4))) if self._constant_terms.rows == 3 else "")+f" {COLORS.bold(COLORS.white("="))} {COLORS.bold(COLORS.yellow(str(self._constant_terms[_][0])))}" for _ in range(self._constant_terms.rows)])+f"\n\n {COLORS.bold(COLORS.cyan("x"))} {COLORS.bold(COLORS.white("="))} {COLORS.bold(COLORS.yellow(str(self.x)))}{f"; {COLORS.bold(COLORS.blue("y"))} {COLORS.bold(COLORS.white("="))} {COLORS.bold(COLORS.yellow(str(self.y)))}" if len(self._res) >= 2 else ""}{f"; {COLORS.bold(COLORS.purple("z"))} {COLORS.bold(COLORS.white("="))} {COLORS.bold(COLORS.yellow(str(self.z)))}" if len(self._res) == 3 else ""}"

    @property
    def x(self) -> float: return self[0]
    @property
    def y(self) -> float: return self[1]
    @property
    def z(self) -> float: return self[2]
    @property
    def coefficients(self) -> Matrix: return self._coefficients.clone(False)
    @property
    def constant_terms(self) -> Matrix: return self._constant_terms.clone(False)

    @staticmethod
    def resolve_equation(coefficients: Matrix, constant_terms: Matrix) -> tuple[float]:
        if coefficients.columns != coefficients.rows or coefficients.columns > 3: raise NotImplementedError
        if coefficients.rows != constant_terms.rows or constant_terms.columns != 1: raise TypeError("Constant terms must have a height of coefficient terms and a width of 1.")
        _ = coefficients.inverse() * constant_terms
        return tuple([round(__[0],3) for __ in _])

