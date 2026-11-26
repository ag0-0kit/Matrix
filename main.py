from matrix.equations import resolve_equation
from matrix.matrix import Matrix

coefficients_1 = Matrix([[2,3],[1,2]])
constant_terms_1 = Matrix([[8],[5]])
print(coefficients_1)
print(constant_terms_1)
print(resolve_equation(coefficients_1, constant_terms_1))

coefficients_2 =Matrix([[1,1,1],[2,-1,1],[1,2,-1]])
constant_terms_2 = Matrix([[6],[3],[2]])
print(coefficients_2)
print(constant_terms_2)
print(resolve_equation(coefficients_2, constant_terms_2))
print(Matrix.ZERO(3,3))