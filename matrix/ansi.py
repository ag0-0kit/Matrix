def _c(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m"

def black(t):  return _c("90", t)
def red(t):    return _c("91", t)
def green(t):  return _c("92", t)
def yellow(t): return _c("93", t)
def blue(t):   return _c("94", t)
def purple(t): return _c("95", t)
def cyan(t):   return _c("96", t)
def white(t):  return _c("97", t)
def bold(t):   return _c("1",  t)
def dim(t):    return _c("2",  t)
def reset(t):  return _c("0",  t)