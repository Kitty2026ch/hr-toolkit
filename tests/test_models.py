"""
test_employee_pydantic.py
测试_parse_date/class Employee字段校验及Department列表管理逻辑，及前面三者中的方法验证。

覆盖范围：
--------------------------------------------------------------------------------------------------------
1._parse_date:
datetime转为date;"%Y-%m-%d"和"%Y/%m/%d"转为date;字符串不能转为date的情形;非date不能转为date;date为正常值

2.class Employee:
2.1__post_init__:
1)name和dept的正常值，非str,空值；
2)salary为正常值，bool，not(int,float)，无限值，小于零；
3)Employee(Frozen=True)测试 d=Department(),d.employees.append(),d.employees=[]
4)adjust_salary:正常值，bool,not(int,float),无限制，self.salary+amount<0；

3.Department:
3.1__post_init__:
1)整体赋值测试
3.2 getter tuple测试：
3.3 add_e测试
3.4 add_es测试
3.5sum_salary测试
3.6__str__测试

运行方式：
    pytest test_employee.py -v (or -q)
    
"""
from __future__ import annotations  #必须在第一行
from hw_pydantic import parse_date,Employee,Department,InvalidSalaryError,MissingFieldError,FieldTypeError,FieldValueError
from datetime import datetime,date
from dataclasses import FrozenInstanceError
import math
import pytest
import re
#------------------------—_parse_date-------------------------------------
class TestParseDate:  #error,missing Class
    def test_parse_date_accepts_convert_datetime(self): #error,missing self
        """ datetime -> date """
        assert parse_date(datetime(2026,11,8,22,20))==date(2026,11,8) #error, 写为datetime.datetime

    def test_parse_date_accepts_good_date(self):
        """ date,keep the same """
        assert parse_date(date(2026,11,8))==date(2026,11,8)
    
    @pytest.mark.parametrize("str_date,expected_date",[("2026/11/9",date(2026,11,9)),("2026-11-8",date(2026,11,8))])
    def test_parse_date_accepts_parse_str(self,str_date,expected_date):
        """ parse str -> date """
        assert parse_date(str_date)==expected_date

    @pytest.mark.parametrize("bad_str_date",["2026/14/1","2026-13-1","July-07-2026","Jul-07-26"," ","11-06-26"])
    def test_parse_date_rejects_bad_str_date(self,bad_str_date):
        """ rejects bad_str_date"""
        with pytest.raises(FieldValueError,match="日期格式字符串须是'%Y-%m-%d','%Y/%m/%d'格式"):
            parse_date(bad_str_date)

    @pytest.mark.parametrize("bad_date",[12345,0.1,True,False,[date(2026,11,9)]])
    def test_parse_date_rejects_bad_date(self,bad_date):
        """ rejects not date """
        with pytest.raises(FieldTypeError,match="日期必须是datetime/date/str"): #pytest.raises,不是pytest.raise
            parse_date(bad_date)
            
#-------------------------Employee---------------------------------------
class TestEmployee:
    @pytest.mark.parametrize("field",["name","dept"])
    @pytest.mark.parametrize("bad_value",[1234,-0.1,None,False,True])
    def test_name_dept_rejects_not_str(self,field,bad_value):
        kwargs={"name":"Kitty","dept":"PD","start_date":"2024-4-1","salary":20000}
        kwargs[field]=bad_value
        with pytest.raises(FieldTypeError,match=f"{field}必须是字符串"):
            Employee(**kwargs)
            
    @pytest.mark.parametrize("field",["name","dept"])
    @pytest.mark.parametrize("blank",[""," ","\t","\n "])
    def test_name_rejects_blank(self,field,blank):
        kwargs={"name":"Kitty","dept":"PD","start_date":"2024-4-1","salary":20000}
        kwargs[field]=blank
        with pytest.raises(MissingFieldError,match=f"{field}不能是空值"):  
            Employee(**kwargs)

    @pytest.mark.parametrize("salary",[None,True,False,"20000",[20000.5]])
    def test_salary_rejects_bool_and_not_value(self,salary):
        with pytest.raises(FieldTypeError,match="salary必须是数值"): 
            Employee("Kitty","PD",date(2026,1,2),salary)

    @pytest.mark.parametrize("salary",[-1000,-0.5])
    def test_salary_rejects_negative(self,salary):
        with pytest.raises(InvalidSalaryError,match="salary不能为负数"): 
            Employee("Kitty","PD",date(2026,1,2),salary)

    @pytest.mark.parametrize("salary",[math.inf,-math.inf])
    def test_salary_rejects_infinite(self,salary):
        with pytest.raises(FieldValueError,match="salary必须是有限数"):  
            Employee("Kitty","PD",date(2026,1,2),salary)
     
    def test_valid_creation(self):
        e=Employee("Kitty","PD",date(2024,4,1),0)
        assert e.name=="Kitty"
        assert e.dept=="PD"
        assert e.start_date==date(2024,4,1)
        assert e.salary==0

    @pytest.mark.parametrize("amount",[None,True,False,"20000",[20000.5]])
    def test_adjust_salary_rejects_bad_type(self,amount):
        e=Employee("Kitty","PD",date(2024,4,1),10000)
        with pytest.raises(FieldTypeError,match="amount必须是数值"):
            e.adjust_salary(amount)   

    @pytest.mark.parametrize("amount",[math.inf,-math.inf])
    def test_adjust_salary_rejects_infinite(self,amount): 
        e=Employee("Kitty","PD",date(2024,4,1),10000)
        with pytest.raises(FieldValueError,match="amount必须是有限数"):
            e.adjust_salary(amount) 

    def test_adjust_salary_accepts(self):
        e=Employee("Kitty","PD","2024/04/01",10000)
        assert e.salary==10000
        assert e.adjust_salary(-10000)==0
     
    def test_adjust_salary_negative(self):
        e=Employee("Kitty","PD","2024/04/01",10000)
        with pytest.raises(InvalidSalaryError,match="调整后的薪资不能小于0"):
            e.adjust_salary(-20000)

    def test_tenure_years_future_date(self):
        future=date((date.today()).year+1,11,9)
        e=Employee("Kitty","PD",future,10000)
        assert e.tenure_years==0.0

    def test_tenure_years_good(self):
        e=Employee("Kitty","PD",date(2024,4,1),10000)
        assert e.tenure_years>0.0
        
#-------------------------Department-------------------------------------
class TestDepartment:
    def test__entire_input_accepts(self):
        """测试employees输入为list、输出为tuple,e是Employee类型,employees长度"""
        d=Department([Employee("Kitty","PD","2024-4-1",20000),Employee("Leo","IT","2026/6/1",25000)])
        assert type(d._employees)==list
        assert type(d.employees)==tuple
        assert len(d.employees)==2
        for e in d._employees:
            assert type(e).__name__=="Employee"

    def test_validate_rejects_tuple(self):
        with pytest.raises(FieldTypeError,match=f"employees必须是list,收到tuple"):
            d=Department((("Kitty","PD","2024-4-1",20000),("Leo","IT","2026/6/1",25000)))

    def test_validate_rejects_str(self):
        with pytest.raises(FieldTypeError,match="employees必须是list,收到str"):
            d=Department("not a list")

    def test_validate_rejects_ei(self):
        d=Department()
        with pytest.raises(FieldTypeError,match=re.escape("employees[1]必须是Employee")):  #或 employees\[1\]必须是Employee
            d._validate([Employee("Kitty","PD",date(2024,4,1),20000),("Leo","IT",date(2026,2,1),25000)])

    def test_employees_no_setter(self):
        """ property no setter -> error """
        d=Department()
        with pytest.raises(AttributeError):
            d.employees=[Employee("Kitty","PD",date(2026,11,9),30000),Employee('Leo','IT',"2026-02-01",25000)]
        
    def test_validate_rejects_append_error(self): 
        """property tuple -> immutable """
        d=Department()
        with pytest.raises(Exception):
            d.employees.append(Employee("Kitty","PD",date(2026,11,9),30000))

    def test_validate_rejects_extend_error(self):
        """property tuple -> immutable """
        d=Department()
        with pytest.raises(Exception):
            d.employees.extend([Employee("Kitty","PD",date(2024,4,1),20000),Employee("Leo","IT",date(2026,2,1),25000)])

    def test_add_e_accepts(self):
        d=Department()
        d.add_e(Employee("Kitty","PD",date(2024,4,1),20000))
        assert type(d.employees[0])==Employee
        assert len(d.employees)==1

    def test_add_es_accepts(self):  
        d=Department()
        d.add_es([Employee("Kitty","PD",date(2024,4,1),20000),Employee("Leo","IT",date(2026,2,1),25000)])
        assert type(d.employees[0])==Employee
        assert len(d.employees)==2

    def test_add_es_rejects_not_list(self):
        d=Department()
        with pytest.raises(FieldTypeError,match=f"employees必须是list,收到tuple"):
            d.add_es((Employee("Kitty","PD","2024-4-1",20000),Employee("Leo","IT","2026/6/1",25000)))
            
    def test_sum_salary_accepts(self):
        d=Department([Employee("Kitty","PD","2024-4-1",20000),Employee("Leo","IT","2026/6/1",25000),Employee("Emma","Retail","2026/6/1",35000)])
        assert d.sum_salary()==80000
        assert len(d.employees)==3

    def test_sum_salary_accepts_blank(self):
        d=Department()
        assert d.sum_salary()==0
        assert len(d.employees)==0