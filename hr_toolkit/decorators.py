import functools
import time
from typing import Callable,Any,TypeVar,ParamSpec,Concatenate

P=ParamSpec("P")
R=TypeVar("R")

def timer(func:Callable[P,R]) -> Callable[P,R]:
    @functools.wraps(func)
    def wrapper_timer(*args:P.args,**kwargs:P.kwargs)->R: #wrapper_timer的类型Callable[...,Any]
        start_time=time.perf_counter()
        value=func(*args,**kwargs)
        end_time=time.perf_counter()
        run_time=end_time-start_time
        print(f"Finished {func.__name__} in {run_time:.4f} secs")
        return value
    return wrapper_timer

def log_call(func:Callable[P,R]) -> Callable[P,R]:
    @functools.wraps(func)
    def wrapper_log_call(*args:P.args,**kwargs:P.kwargs) -> R:
        args_repr=[repr(a) for a in args]
        kwargs_repr=[f"{k}={v!r}" for k,v in kwargs.items()] #error f"{k}=repr(v)"
        signature=", ".join(args_repr+kwargs_repr)
        print(f"Calling {func.__name__} ({signature})") #注意（）的位置，在参数的外部
        value=func(*args,**kwargs)
        print(f"{func.__name__}() returned {repr(value)}")
        return value
    return wrapper_log_call