from __future__ import annotations
from dataclasses import dataclass,field 
from datetime import datetime,date
from typing import List,Union,Sequence
import math

class InvalidSalaryError(Exception):
    """salary必须>=0"""

class MissingFieldError(Exception):
    """必填字段缺失或为空"""

class FieldTypeError(Exception):
    """字段类型不正确(name和dept非字符串/salary非float/start_date非日期或非可转为日期的字符串)"""

class FieldValueError(Exception):
    """字段类型正确但值不合法(如：salary non/非有限/小于0、start_date无法解析)"""

def parse_date(value:Union[datetime|date|str],field_name:str="date") ->date:  #模块独立的原因：可复用，可独立测试
    if isinstance(value,datetime): 
        return value.date() 
    elif isinstance(value,date): 
        return value
    elif isinstance(value,str): 
        for fmt in ("%Y-%m-%d","%Y/%m/%d"): 
            try: 
                return datetime.strptime(value,fmt).date() 
                #错误了写了break，因为return 返回就会退出循环，不会执行到这一部分，除非上一步 value=datetime.strptime(value,fmt).date() ，然后在循环结束后return value
            except ValueError: 
                continue 
        raise FieldValueError(f"日期格式字符串须是'%Y-%m-%d','%Y/%m/%d'格式") 
    else:
        raise FieldTypeError(f"日期必须是datetime/date/str")

@dataclass
class Employee: 
    name:str
    dept:str
    start_date:date
    salary:float
    
    def __post_init__(self)->None:
        #在class Employee(frozen=True)的情况下，采用这种方式赋值
        #object.__setattr__(self,"start_date",parse_date(self.start_date,"start_date"))
        self.start_date=parse_date(self.start_date,"start_date")
        
        for field_name in ("name","dept"):
            value=getattr(self,field_name)
            if not isinstance(value,str):
                raise FieldTypeError(f"{field_name}必须是字符串")
            if not value.strip():
                raise MissingFieldError(f"{field_name}不能是空值")
            
        if isinstance(self.salary,bool) or not isinstance(self.salary,(int,float)):
            raise FieldTypeError("salary必须是数值")
        if not math.isfinite(self.salary):
            raise FieldValueError("salary必须是有限数")
        if self.salary<0:
            raise InvalidSalaryError("salary不能为负数")

    def adjust_salary(self,amount:float)-> float:
        if isinstance(amount,bool) or not isinstance(amount,(int,float)):
            raise FieldTypeError("amount必须是数值")
        if not math.isfinite(amount):
            raise FieldValueError("amount必须是有限数")
        if self.salary+amount<0:
            raise InvalidSalaryError("调整后的薪资不能小于0")
        self.salary+=amount
        return self.salary

    @property  #error 忘记加 @property
    def tenure_years(self)->float:
        end_date=date.today()  #error，写为today(),没有加date.today()
        if end_date<self.start_date:
            tenure_years=0.0
        else:
            tenure_years=round((end_date-self.start_date).days/365.25,2)
        return tenure_years

    def __str__(self) ->str:
        return f"{self.__class__.__name__} ({self.name!r},{self.dept!r},{self.start_date},{self.salary})"

@dataclass 
class Department: 
    _employees:list[Employee]=field(default_factory=list)
    
    def __post_init__(self)-> None:
        self._validate(self._employees)

    @property  #d.employees = [],AttributeError（没有 setter）
    def employees(self) -> tuple[Employee,...]:  #d.employees.append(...), AttributeError（tuple 没有 append） 
        return tuple(self._employees)

    @staticmethod  #里面没有self 和 cls
    def _validate(seq:Sequence[object])->None: 
        # 独立的原因，如有setter功能（只设getter)或 整体清除并添加数据，可复用；add_es也可复用;
        #_validate：这是department自己的辅助函数，外部别依赖它
        # 只校验，不返回函数，返回None
        if not isinstance(seq,list):
            raise FieldTypeError(f"employees必须是list,收到{type(seq).__name__}")
        for i,e in enumerate(seq):
            if not isinstance(e,Employee):
                raise FieldTypeError(f"employees[{i}]必须是Employee,收到{type(e).__name__}")
              
    def add_e(self,e:Employee) -> None:
        if not isinstance(e,Employee):
            raise FieldTypeError("add_e需是Employee")
        self._employees.append(e) 

    def add_es(self,es:list[Employee])-> None:
        self._validate(es)
        self._employees.extend(es)
    
    def sum_salary(self)->float:
        return sum(e.salary for e in self._employees)

    def __str__(self) -> str:
        n=len(self._employees)
        word="employee" if n==1 else "employees"
        return f"{self.__class__.__name__} ({n} {word})"

