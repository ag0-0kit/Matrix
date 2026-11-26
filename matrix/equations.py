from .matrix import Matrix

def resolve_equation(coefficients: Matrix, constant_terms: Matrix) -> tuple:
    if coefficients.columns != coefficients.rows or coefficients.columns > 3: raise NotImplementedError
    if coefficients.rows != constant_terms.rows and constant_terms != 1: raise TypeError
    _ = coefficients.inverse() * constant_terms
    return tuple([round(__[0],3) for __ in _])

