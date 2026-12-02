from matrix.equations import Equation
from matrix.matrix import Matrix

coefficients_1 = Matrix([[2,3],[1,2]])
constant_terms_1 = Matrix([[8],[5]])
print(coefficients_1)
print(constant_terms_1)
print(Equation(coefficients_1, constant_terms_1))

coefficients_2 =Matrix([[10,0,1],[2,-1,0],[1,2,-1]])
constant_terms_2 = Matrix([[6],[3],[2]])
print(coefficients_2)
print(constant_terms_2)
print(Equation(coefficients_2, constant_terms_2))
print(Matrix.ZERO(3,3))
m = Matrix.ZERO(3,3)
m[0][0] = 1
print(m)
m[1] = [1,2,3]
print(m)
m.values = [[1,2],[3,4]]
print(m)