from __future__ import annotations

import copy
from . import ansi as COLORS
from .error import UnmutableObject, warn

type MatrixValues = list[list[float|int]]

class CList(list): 
    def __setitem__(self, *args, **kwargs): return self._on_set_item(*args, **kwargs) if hasattr(self, "_on_set_item") else super().__setitem__(*args, **kwargs)

class Matrix():
    """
    [[1,2,3],
     [4,5,6],
     [7,8,9]]
    """

    def __init__(self, matrix: MatrixValues | None = None):
        self.__matrix: MatrixValues = []
        self._rows: int = 1
        self._columns: int = 1
        self.__locked: bool = False
        if matrix is not None:
            _ = self.get_matrix_lenght(matrix)
            if _ == None or 0 in _: raise TypeError("matrix must be a proper MatrixValues object.")
            self._rows, self._columns, self.__matrix = _[0], _[1], matrix

    def __setvalue__(self, row: int, column: int, value: float|int):
        if self.__locked: warn(f"Cannot mutate matrix values whilst locked. (At object: Column: {str(column)}, Row: {str(row)}, on {self.__repr__()})", UserWarning); return
        if type(row) != int or type(column) != int: raise TypeError("row and column values must be integers.")
        if not Matrix.IS_NUMBER(value): raise TypeError("value value must be a number.")
        if row < 0 or row >= self.rows or column < 0 or column >= self.columns: raise IndexError("row or column index out of range.")
        self.__matrix[row][column] = value

    def __getitem__(self, idx: int) -> CList:
        if type(idx) != int: raise TypeError("row index must be an integer.")
        if len(self.__matrix) <= idx or idx < 0: raise IndexError("row index out of range.")
        obj = CList(copy.deepcopy(self.__matrix[idx]))
        obj._on_set_item = lambda i,v: self.__setvalue__(idx, i, v)
        return obj
    
    def __setitem__(self, idx, value):
        if self.__locked: warn(f"Cannot mutate matrix values whilst locked. (At object: Row: {str(idx)}, on {self.__repr__()})", UserWarning); return
        if type(idx) != int: raise TypeError("row index must be an integer.")
        if len(self.__matrix) <= idx or idx < 0: raise IndexError("row index out of range.")
        if not Matrix.IS_ARRAY_NUMBER(value): raise TypeError("value value must be an array of numbers.")
        if len(value) != self.columns: raise ValueError("value length must correspond to matrix width.")
        self.__matrix[idx] = copy.deepcopy(value)

    def __str__(self) -> str:
        l = max([max([len(str(__)) for __ in _]) for _ in self.__matrix])
        return "┌"+" "*((l+2)*self.columns)+"┐\n"+"│ "+" │\n│ ".join([", ".join([" "*(l-len(str(self[_][__]))) + COLORS.cyan(str(self[_][__])) for __ in range(self.columns)]) for _ in range(self.rows)])+" │\n"+"└"+" "*((l+2)*self.columns)+"┘"
    
    def __eq__(self, other) -> bool:
        if type(other) != Matrix and type(other) != FrozenMatrix: return False
        if self.rows != other.rows or self.columns != other.columns: return False
        return set([self[_][__] == other[_][__] for __ in range(self.columns) for _ in range(self.rows)]) == set([True])

    def __add__(self, other) -> Matrix:
        if type(other) != Matrix and type(other) != FrozenMatrix: raise TypeError(f"Cannot add {type(other)} and Matrix.")
        if self.rows != other.rows or self.columns != other.columns: raise TypeError("Cannot add matrices of different sizes.")
        return Matrix([[self[__][_]+other[__][_] for _ in range(self.columns)] for __ in range(self.rows)])

    def __sub__(self, other) -> Matrix:
        if type(other) != Matrix and type(other) != FrozenMatrix: raise TypeError(f"Cannot substract {type(other)} and Matrix.")
        if self.rows != other.rows or self.columns != other.columns: raise TypeError("Cannot substract matrices of different sizes.")
        return Matrix([[self[__][_]-other[__][_] for _ in range(self.columns)] for __ in range(self.rows)])

    def __mul__(self, other) -> Matrix:
        if type(other) == float or type(other) == int: return Matrix([[__*other for __ in _] for _ in self.__matrix])
        if type(other) != Matrix and type(other) != FrozenMatrix: raise TypeError(f"Cannot multiply {type(other)} and Matrix.")
        if self.columns != other.rows: raise TypeError(f"Height of the first matrix ({self.__repr__}) doesn't equal width of the second matrix ({other.__repr__}).")
        return Matrix([[sum([self[_][___]*other[___][__] for ___ in range(self.columns)]) for __ in range(other.columns)] for _ in range(self.rows)])

    def __pow__(self, other) -> Matrix:
        if type(other) != int: raise TypeError("power must be an integer.")
        if other < 0: return self.inverse()**(-other)
        if self.columns != self.rows or type(other) != int: raise TypeError("Matrix must be square.")
        if other == 0: return Matrix([[1 if row == column else 0 for column in range(self.columns)] for row in range(self.rows)])
        r = self.clone(True)
        for _ in range(other-1): r.redefine((r * r).values)
        return r

    def redefine(self, matrix: MatrixValues):
        if self.__locked: warn(f"Cannot mutate matrix values whilst locked. (At object: {self.__repr__()})", UserWarning); return
        _ = self.get_matrix_lenght(matrix)
        if _ == None or 0 in _: raise TypeError("matrix must be a proper MatrixValues.")
        self._rows, self._columns, self.__matrix = _[0], _[1], matrix

    def clone(self, mutable: bool = True) -> Matrix:
        obj = Matrix(copy.deepcopy(self.__matrix))
        if not mutable: obj.demutabilize()
        return obj

    def transpose(self) -> Matrix: return Matrix([[self[__][_] for __ in range(self.rows)] for _ in range(self.columns)])

    def determinant(self) -> float:
        if self.columns != self.rows: raise TypeError("Matrix must be square.")
        if self.columns == 1: return self[0][0]
        elif self.columns == 2: return self[0][0]*self[1][1]-self[0][1]*self[1][0]
        elif self.columns == 3: return self[0][0]*self[1][1]*self[2][2]+self[0][1]*self[1][2]*self[2][0]+self[0][2]*self[1][0]*self[2][1]-self[0][2]*self[1][1]*self[2][0]-self[0][1]*self[1][0]*self[2][2]-self[0][0]*self[1][2]*self[2][1]
        else: raise NotImplementedError

    def matrix_of_cofactors(self) -> Matrix:
            if self.columns != self.rows: raise TypeError("Matrix must be square.")
            if self.columns == 1: return Matrix([[1]])
            elif self.columns == 2: return Matrix([[self[1][1],-self[1][0]],[-self[0][1],self[0][0]]])
            elif self.columns == 3: return Matrix([[(self[1][1]*self[2][2]-self[1][2]*self[2][1]),-(self[1][0]*self[2][2]-self[1][2]*self[2][0]),(self[1][0]*self[2][1]-self[1][1]*self[2][0])],[-(self[0][1]*self[2][2]-self[0][2]*self[2][1]),(self[0][0]*self[2][2]-self[0][2]*self[2][0]),-(self[0][0]*self[2][1]-self[0][1]*self[2][0])],[(self[0][1]*self[1][2]-self[0][2]*self[1][1]),-(self[0][0]*self[1][2]-self[0][2]*self[1][0]),(self[0][0]*self[1][1]-self[0][1]*self[1][0])]])
            else: raise NotImplementedError

    def adjugate(self) -> Matrix: return self.matrix_of_cofactors().transpose()

    def inverse(self) -> Matrix:
        if self.columns != self.rows: raise TypeError("Matrix must be square.")
        if self.columns in [1,2,3]: return self.adjugate()*(1/self.determinant())
        else: raise NotImplementedError

    def lock(self): self.__locked = True
    def unlock(self): self.__locked = False
    def demutabilize(self): self.__class__ = FrozenMatrix

    @property
    def rows(self) -> int: return self._rows
    @property
    def height(self) -> int: return self._rows

    @property
    def columns(self) -> int: return self._columns
    @property
    def width(self) -> int: return self._columns

    @property
    def values(self) -> MatrixValues: return self.__matrix
    @values.setter
    def values(self, matrix: MatrixValues): self.redefine(matrix)

    @property
    def locked(self): return self.__locked

    @staticmethod
    def get_matrix_lenght(matrix: MatrixValues) -> tuple[int,int] | None:
        if type(matrix) != list: return None
        __ = set([len(_) if Matrix.IS_ARRAY_NUMBER(_) else -1 for _ in matrix])
        if len(__) != 1 or -1 in __: return None
        return (len(matrix), len(matrix[0]))

    @staticmethod
    def ZERO(rows: int, columns: int) -> Matrix: return Matrix([[0 for _ in range(columns)] for __ in range(rows)])
    @staticmethod
    def IS_NUMBER(object) -> bool: return type(object) == int or type(object) == float
    @staticmethod
    def IS_ARRAY_NUMBER(object) -> bool: return type(object) == list and (not False in [Matrix.IS_NUMBER(_) for _ in object])

class FrozenMatrix(Matrix):
    def __init__(self, matrix: MatrixValues | None = None): super().__init__(matrix)
    def __setvalue__(self, *args, **kwargs): raise UnmutableObject("Cannot mutate frozen matrix.", self.__repr__())
    def __setitem__(self, *args, **kwargs): raise UnmutableObject("Cannot mutate frozen matrix.", self.__repr__())
    def redefine(self, *args, **kwargs): raise UnmutableObject("Cannot mutate frozen matrix.", self.__repr__())
    def lock(self, *args, **kwargs): raise NotImplementedError
    def unlock(self, *args, **kwargs): raise NotImplementedError
    def demutabilize(self, *args, **kwargs): raise NotImplementedError
    def __getitem__(self, idx: int) -> CList:
        if type(idx) != int: raise TypeError("row index must be an integer.")
        if len(self._Matrix__matrix) <= idx or idx < 0: raise IndexError("row index out of range.")
        return CList(copy.deepcopy(self._Matrix__matrix[idx]))
    @property 
    def locked(self, *args, **kwargs): return True
    def clone(self, mutable: bool = False) -> Matrix: return super().clone(mutable)