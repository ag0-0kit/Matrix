import unittest
import warnings
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from matrix.equations import Equation
from matrix.error import UnmutableObject
from matrix.matrix import FrozenMatrix, Matrix


class MatrixTest(unittest.TestCase):
    def test_construction_and_dimensions(self):
        matrix = Matrix([[1, 2, 3], [4, 5, 6]])

        self.assertEqual(matrix.rows, 2)
        self.assertEqual(matrix.height, 2)
        self.assertEqual(matrix.columns, 3)
        self.assertEqual(matrix.width, 3)
        self.assertEqual(matrix.values, [[1, 2, 3], [4, 5, 6]])

    def test_rejects_invalid_construction(self):
        invalid_values = (
            None,
            [],
            [1, 2],
            [[1, 2], [3]],
            [[1, "two"]],
            (1, 2),
        )

        for values in invalid_values:
            with self.subTest(values=values):
                if values is None:
                    matrix = Matrix(values)
                    self.assertEqual(matrix.values, [])
                elif values == (1, 2):
                    with self.assertRaises(TypeError):
                        Matrix(values)
                else:
                    with self.assertRaises(TypeError):
                        Matrix(values)

    def test_index_and_row_mutation(self):
        matrix = Matrix([[1, 2], [3, 4]])

        matrix[0][1] = 20
        self.assertEqual(matrix.values, [[1, 20], [3, 4]])

        matrix[1] = [30, 40]
        self.assertEqual(matrix.values, [[1, 20], [30, 40]])

        with self.assertRaises(IndexError):
            _ = matrix[2]
        with self.assertRaises(IndexError):
            matrix[0][2] = 10
        with self.assertRaises(TypeError):
            matrix["0"] = [1, 2]
        with self.assertRaises(ValueError):
            matrix[0] = [1]

    def test_redefine_clone_and_zero(self):
        matrix = Matrix([[1, 2]])
        matrix.redefine([[3, 4, 5]])
        self.assertEqual(matrix.values, [[3, 4, 5]])

        clone = matrix.clone()
        clone[0][0] = 9
        self.assertEqual(matrix.values, [[3, 4, 5]])
        self.assertEqual(clone.values, [[9, 4, 5]])

        frozen_clone = matrix.clone(False)
        self.assertIsInstance(frozen_clone, FrozenMatrix)

        zero = Matrix.ZERO(2, 3)
        self.assertEqual(zero.values, [[0, 0, 0], [0, 0, 0]])

    def test_equality_and_arithmetic(self):
        a = Matrix([[1, 2], [3, 4]])
        b = Matrix([[5, 6], [7, 8]])

        self.assertEqual(a, Matrix([[1, 2], [3, 4]]))
        self.assertNotEqual(a, b)
        self.assertEqual(a + b, Matrix([[6, 8], [10, 12]]))
        self.assertEqual(b - a, Matrix([[4, 4], [4, 4]]))
        self.assertEqual(a * 3, Matrix([[3, 6], [9, 12]]))

    def test_matrix_multiplication_and_transpose(self):
        a = Matrix([[1, 2], [3, 4]])
        b = Matrix([[5, 6], [7, 8]])

        self.assertEqual(a * b, Matrix([[19, 22], [43, 50]]))
        self.assertEqual(a.transpose(), Matrix([[1, 3], [2, 4]]))

        with self.assertRaises(TypeError):
            Matrix([[1, 2, 3]]) * Matrix([[1, 2], [3, 4]])

    def test_determinant_adjugate_inverse_and_power(self):
        one = Matrix([[5]])
        two = Matrix([[1, 2], [3, 4]])
        three = Matrix([[1, 2, 3], [0, 1, 4], [5, 6, 0]])

        self.assertEqual(one.determinant(), 5)
        self.assertEqual(two.determinant(), -2)
        self.assertEqual(three.determinant(), 1)
        self.assertEqual(two.matrix_of_cofactors(), Matrix([[4, -3], [-2, 1]]))
        self.assertEqual(
            three.matrix_of_cofactors(),
            Matrix([[-24, 20, -5], [18, -15, 4], [5, -4, 1]]),
        )
        self.assertEqual(two.adjugate(), Matrix([[4, -2], [-3, 1]]))
        self.assertEqual(
            three.adjugate(),
            Matrix([[-24, 18, 5], [20, -15, -4], [-5, 4, 1]]),
        )
        self.assertEqual(two.inverse(), Matrix([[-2, 1], [1.5, -0.5]]))
        self.assertEqual(two ** 2, Matrix([[7, 10], [15, 22]]))
        self.assertEqual(two ** 0, Matrix([[1, 0], [0, 1]]))

        with self.assertRaises(TypeError):
            Matrix([[1, 2, 3]]) .determinant()
        with self.assertRaises(NotImplementedError):
            Matrix([[1, 2, 3, 4], [0, 1, 2, 3], [0, 0, 1, 2], [0, 0, 0, 1]]).determinant()

    def test_lock_warns_and_prevents_mutation(self):
        matrix = Matrix([[1, 2]])
        matrix.lock()

        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            matrix[0][0] = 9
            matrix[0] = [3, 4]
            matrix.redefine([[5, 6]])
            matrix.values = [[7, 8]]

        self.assertEqual(matrix.values, [[1, 2]])
        self.assertEqual(len(caught), 4)

    def test_frozen_matrix_rejects_mutation(self):
        matrix = Matrix([[1, 2]])
        matrix.demutabilize()

        self.assertIsInstance(matrix, FrozenMatrix)
        with self.assertRaises(UnmutableObject):
            matrix.redefine([[3, 4]])
        with self.assertRaises(UnmutableObject):
            matrix[0] = [3, 4]

        with self.assertRaises(NotImplementedError):
            matrix.clone(False).demutabilize()


class EquationTest(unittest.TestCase):
    def test_two_variable_equation(self):
        coefficients = Matrix([[2, 3], [1, 2]])
        constants = Matrix([[8], [5]])
        equation = Equation(coefficients, constants)

        self.assertEqual(equation(), (1.0, 2.0))
        self.assertEqual(equation.x, 1.0)
        self.assertEqual(equation.y, 2.0)
        self.assertIsInstance(equation.coefficients, FrozenMatrix)
        self.assertIsInstance(equation.constant_terms, FrozenMatrix)

    def test_three_variable_equation(self):
        coefficients = Matrix([[10, 0, 1], [2, -1, 0], [1, 2, -1]])
        constants = Matrix([[6], [3], [2]])
        equation = Equation(coefficients, constants)

        self.assertEqual(equation(), (0.933, -1.133, -3.333))
        self.assertEqual(equation.z, -3.333)

    def test_equation_validation(self):
        with self.assertRaises(TypeError):
            Equation(Matrix([[1, 2], [3, 4]]), Matrix([[5], [6], [7]]))
        with self.assertRaises(TypeError):
            Equation(Matrix([[1, 2], [3, 4]]), Matrix([[5, 6], [7, 8]]))
        with self.assertRaises(NotImplementedError):
            Equation(
                Matrix([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]),
                Matrix([[1], [2], [3], [4]]),
            )


if __name__ == "__main__":
    unittest.main()