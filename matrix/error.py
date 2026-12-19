import warnings
class ButterNotFound(Exception): pass
class UnmutableObject(Exception):
    def __init__(self, message: str, object_name: str): self.message = message; self.object_name = object_name; super().__init__(message)
    def __str__(self) -> str: return f"{self.message} (At object: {self.object_name})"

def warn(message: str, category: type[Warning] | None = None): _ = warnings.formatwarning; warnings.formatwarning = lambda msg, ctg, *args, **kwargs: f"{ctg.__name__}: {msg}\n"; warnings.warn(message, category); warnings.formatwarning = _