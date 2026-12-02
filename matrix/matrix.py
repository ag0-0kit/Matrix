import copy
from . import ansi as COLORS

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
        if matrix:
            _ = self.get_matrix_lenght(matrix)
            if _ == None or 0 in _: raise TypeError()
            self._rows, self._columns, self.__matrix = _[0], _[1], matrix

    def __setvalue__(self, row: int, column: int, value: float|int):
        if type(row) != int or type(column) != int or not Matrix.IS_NUMBER(value): raise TypeError()
        if row < 0 or row >= self.rows or column < 0 or column >= self.columns: raise ValueError()
        self.__matrix[row][column] = value

    def __getitem__(self, idx: int) -> CList:
        if len(self.__matrix) <= idx: raise IndexError()
        obj = CList(copy.deepcopy(self.__matrix[idx]))
        obj._on_set_item = lambda i,v: self.__setvalue__(idx, i, v)
        return obj
    
    def __setitem__(self, idx, value):
        if type(idx) != int: raise TypeError()
        if len(self.__matrix) <= idx: raise IndexError()
        if not Matrix.IS_ARRAY_NUMBER(value): raise TypeError()
        if len(value) != self.columns: raise ValueError()
        self.__matrix[idx] = copy.deepcopy(value)

    def __str__(self) -> str:
        l = max([max([len(str(__)) for __ in _]) for _ in self.__matrix])
        return "┌"+" "*((l+2)*self.columns)+"┐\n"+"│ "+" │\n│ ".join([", ".join([" "*(l-len(str(self[_][__]))) + COLORS.cyan(str(self[_][__])) for __ in range(self.columns)]) for _ in range(self.rows)])+" │\n"+"└"+" "*((l+2)*self.columns)+"┘"
    
    def __eq__(self, other) -> bool:
        if self.rows != other.rows or self.columns != other.columns or type(other) != Matrix: return False
        return set([self[_][__] == other[_][__] for __ in range(self.columns) for _ in range(self.rows)]) == set([True])

    def __add__(self, other) -> Matrix:
        if self.rows != other.rows or self.columns != other.columns or type(other) != Matrix: raise TypeError()
        return Matrix([[self[__][_]+other[__][_] for _ in range(self.columns)] for __ in range(self.rows)])

    def __sub__(self, other) -> Matrix:
        if self.rows != other.rows or self.columns != other.columns or type(other) != Matrix: raise TypeError()
        return Matrix([[self[__][_]-other[__][_] for _ in range(self.columns)] for __ in range(self.rows)])

    def __mul__(self, other) -> Matrix:
        if type(other) == float or type(other) == int: return Matrix([[__*other for __ in _] for _ in self.__matrix])
        if self.columns != other.rows or type(other) != Matrix: raise TypeError()
        return Matrix([[sum([self[_][___]*other[___][__] for ___ in range(self.columns)]) for __ in range(other.columns)] for _ in range(self.rows)])

    def __pow__(self, other) -> Matrix:
        if other == -1: return self.inverse()
        if self.columns != self.rows or type(other) != int or other <= 0: raise TypeError()
        r = self.clone()
        for _ in range(other-1): r = r * self.clone()
        return r

    def redefine(self, matrix: MatrixValues):
        _ = self.get_matrix_lenght(matrix)
        if _ == None or 0 in _: raise TypeError()
        self._rows, self._columns, self.__matrix = _[0], _[1], matrix

    def clone(self) -> Matrix: return Matrix(copy.deepcopy(self.__matrix))

    def transpose(self) -> Matrix: return Matrix([[self[__][_] for __ in range(self.rows)] for _ in range(self.columns)])

    def determinant(self) -> float:
        if self.columns != self.rows: raise TypeError()
        if self.columns == 1: return self[0][0]
        elif self.columns == 2: return self[0][0]*self[1][1]-self[0][1]*self[1][0]
        elif self.columns == 3: return self[0][0]*self[1][1]*self[2][2]+self[0][1]*self[1][2]*self[2][0]+self[0][2]*self[1][0]*self[2][1]-self[0][2]*self[1][1]*self[2][0]-self[0][1]*self[1][0]*self[2][2]-self[0][0]*self[1][2]*self[2][1]
        else: raise NotImplementedError

    def adjugate(self) -> Matrix:
        if self.columns != self.rows: raise TypeError()
        if self.columns == 1: return Matrix([[1]])
        elif self.columns == 2: return Matrix([[self[1][1],-self[1][0]],[-self[0][1],self[0][0]]])
        elif self.columns == 3: return Matrix([[(self[1][1]*self[2][2]-self[1][2]*self[2][1]),-(self[1][0]*self[2][2]-self[1][2]*self[2][0]),(self[1][0]*self[2][1]-self[1][1]*self[2][0])],[-(self[0][1]*self[2][2]-self[0][2]*self[2][1]),(self[0][0]*self[2][2]-self[0][2]*self[2][0]),-(self[0][0]*self[2][1]-self[0][1]*self[2][0])],[(self[0][1]*self[1][2]-self[0][2]*self[1][1]),-(self[0][0]*self[1][2]-self[0][2]*self[1][0]),(self[0][0]*self[1][1]-self[0][1]*self[1][0])]])
        else: raise NotImplementedError

    def inverse(self) -> Matrix:
        if self.columns != self.rows: raise TypeError()
        if self.columns in [1,2,3]: return self.adjugate().transpose()*(1/self.determinant())
        else: raise NotImplementedError

    @property
    def rows(self) -> int: return self._rows

    @property
    def columns(self) -> int: return self._columns

    @property
    def values(self) -> MatrixValues: return self.__matrix
    @values.setter
    def values(self, matrix: MatrixValues): self.redefine(matrix)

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