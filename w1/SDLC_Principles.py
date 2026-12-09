### step 1: messy code before the principles
### everything is in one block, no functions and no error handling
import random

numbers=[random.randint(1,100) for _ in range(10)]
print("Generated numbers:",numbers)

### calculate the average with a loop
total=0
for n in numbers:
    total+=n
average=total/len(numbers)
print("Average:",average)

### find the max with a loop
max_num=numbers[0]
for n in numbers:
    if n>max_num:
        max_num=n
print("Max:",max_num)

### problems of this code:
### no functions, so the logic can not be used again
### hard to add new things like min or median
### it breaks with an empty list and there are no comments


### step 2: same code with the principles
from typing import List


### make a list of random numbers
def generate_numbers(count:int,lower:int=1,upper:int=100)->List[int]:
    return [random.randint(lower,upper) for _ in range(count)]


### average of the list, empty list is not allowed
def calculate_average(numbers:List[int])->float:
    if not numbers:
        raise ValueError("List of numbers cannot be empty")
    return sum(numbers)/len(numbers)


### biggest number of the list
def find_max(numbers:List[int])->int:
    if not numbers:
        raise ValueError("List of numbers cannot be empty")
    return max(numbers)


### what we get now:
### modularity, each task has its own function
### reusability, the functions work in other projects
### maintainability, it is easy to add min or median later
### reliability, we check for empty lists


### classroom activity step 1: messy pandas code
import pandas as pd

df=pd.read_csv("https://raw.githubusercontent.com/mwaskom/seaborn-data/master/iris.csv")

avg=df['sepal_length'].mean()
print("Average sepal length:",avg)

mx=df['petal_width'].max()
print("Max petal width:",mx)

print(df[df['species']=='setosa'].head())

### problems of this code:
### all the logic is in one block
### we can not use it with other datasets
### it breaks if a column name changes
### no comments for the team


### classroom activity step 2: refactored pandas code
IRIS_URL="https://raw.githubusercontent.com/mwaskom/seaborn-data/master/iris.csv"


### read any csv file and stop if it is empty
def load_data(path:str)->pd.DataFrame:
    try:
        data=pd.read_csv(path)
    except Exception as e:
        raise RuntimeError(f"Could not read the file: {e}")
    if data.empty:
        raise ValueError("The file has no rows")
    return data


### check that the column is in the table
def check_column(data:pd.DataFrame,column:str)->None:
    if column not in data.columns:
        raise KeyError(f"Column '{column}' not found, columns are: {list(data.columns)}")


### average of one column
def column_average(data:pd.DataFrame,column:str)->float:
    check_column(data,column)
    return data[column].mean()


### max value of one column
def column_max(data:pd.DataFrame,column:str)->float:
    check_column(data,column)
    return data[column].max()


### rows where a column has a value
def filter_rows(data:pd.DataFrame,column:str,value)->pd.DataFrame:
    check_column(data,column)
    return data[data[column]==value]


### small report with the three results
def iris_report(path:str=IRIS_URL)->None:
    data=load_data(path)
    print("Average sepal length:",round(column_average(data,"sepal_length"),3))
    print("Max petal width:",column_max(data,"petal_width"))
    print(filter_rows(data,"species","setosa").head())


### run the clean version only when we call this file
if __name__=="__main__":
    nums=generate_numbers(10)
    print("Generated numbers:",nums)
    print("Average:",calculate_average(nums))
    print("Max:",find_max(nums))
    print("-"*40)
    iris_report()

### what we get now:
### each step is a function, so it is modular and easy to test
### the functions work with any csv and any column name
### we have error messages when the file or a column is wrong
### the comments help other people in the team
