# Python Reference — SHAPE Offline Doc Index

## Variables and Data Types

```python
x = 5           # int
y = 3.14        # float
name = "Alice"  # str
flag = True     # bool
nothing = None  # NoneType
```

Check type with `type(x)`. Convert with `int()`, `float()`, `str()`, `bool()`.

## Operators

```python
# Arithmetic
a + b, a - b, a * b, a / b   # basic ops (/ always returns float)
a // b   # floor division
a % b    # modulo
a ** b   # exponentiation

# Comparison
a == b, a != b, a < b, a > b, a <= b, a >= b   # return bool

# Logical
a and b, a or b, not a

# Membership / identity
x in my_list
x is None
```

## Control Structures

```python
# if / elif / else
if x > 0:
    print("positive")
elif x == 0:
    print("zero")
else:
    print("negative")

# for loop
for i in range(5):        # 0 1 2 3 4
    print(i)

for item in my_list:
    print(item)

# while loop
while condition:
    do_something()
    if done:
        break       # exit loop
    if skip:
        continue    # next iteration
```

## Functions

```python
def greet(name, greeting="Hello"):
    """Docstring explains what the function does."""
    return f"{greeting}, {name}!"

result = greet("Bob")            # "Hello, Bob!"
result = greet("Bob", "Hi")     # "Hi, Bob!"

# *args and **kwargs
def variadic(*args, **kwargs):
    for a in args: print(a)
    for k, v in kwargs.items(): print(k, v)

# Lambda (anonymous function)
square = lambda x: x ** 2
```

## Lists

```python
nums = [1, 2, 3, 4, 5]
nums.append(6)          # add to end
nums.insert(0, 0)       # insert at index
nums.remove(3)          # remove first occurrence of value
popped = nums.pop()     # remove and return last item
nums.sort()             # sort in place
sorted_copy = sorted(nums)
nums.reverse()
length = len(nums)

# Slicing
nums[1:3]    # elements at index 1 and 2
nums[::-1]   # reversed copy

# List comprehension
squares = [x**2 for x in range(10)]
evens = [x for x in nums if x % 2 == 0]
```

## Tuples

```python
point = (3, 4)          # immutable — cannot change after creation
x, y = point            # unpacking
single = (42,)          # note trailing comma for single-element tuple
```

## Dictionaries

```python
person = {"name": "Alice", "age": 30}
person["city"] = "NYC"            # add/update key
age = person.get("age", 0)        # safe get with default
del person["city"]                # delete key
"name" in person                  # True — key membership test

for key, value in person.items():
    print(key, value)

keys   = list(person.keys())
values = list(person.values())

# Dict comprehension
squared = {x: x**2 for x in range(5)}
```

## Sets

```python
s = {1, 2, 3}
s.add(4)
s.discard(2)      # remove if present (no error if missing)
a | b             # union
a & b             # intersection
a - b             # difference
```

## Strings

```python
s = "Hello, World!"
s.upper(), s.lower(), s.strip()
s.split(",")          # ['Hello', ' World!']
", ".join(["a","b"])  # 'a, b'
s.replace("World", "Python")
s.startswith("Hello"), s.endswith("!")
f"Name: {name}, Age: {age}"   # f-string formatting
len(s)
s[0], s[-1], s[1:5]           # indexing and slicing
```

## Error Handling

```python
try:
    result = 10 / 0
except ZeroDivisionError as e:
    print(f"Error: {e}")
except (TypeError, ValueError) as e:
    print(f"Type or value error: {e}")
else:
    print("No error occurred")       # runs only if no exception
finally:
    print("Always runs")             # cleanup code

# Raise your own exception
raise ValueError("Invalid input")
```

## File I/O

```python
# Write
with open("output.txt", "w") as f:
    f.write("Hello\n")

# Read all
with open("output.txt", "r") as f:
    content = f.read()

# Read line by line
with open("output.txt", "r") as f:
    for line in f:
        print(line.strip())

# Append
with open("output.txt", "a") as f:
    f.write("Another line\n")
```

## Modules

```python
import os
import sys
from pathlib import Path
from collections import defaultdict, Counter
import json
import math

# Your own module: save as mymodule.py, then:
from mymodule import my_function
```

## Object-Oriented Programming

```python
class Animal:
    def __init__(self, name):   # constructor
        self.name = name        # instance attribute

    def speak(self):
        return f"{self.name} makes a sound."

    def __repr__(self):
        return f"Animal({self.name!r})"

class Dog(Animal):              # inheritance
    def speak(self):            # override
        return f"{self.name} says Woof!"

dog = Dog("Rex")
print(dog.speak())              # Rex says Woof!
isinstance(dog, Animal)         # True
```

## Common Built-ins

```python
len(x)              # length
range(start, stop, step)
enumerate(iterable) # (index, value) pairs
zip(a, b)           # pair elements from two iterables
map(func, iterable)
filter(func, iterable)
sorted(iterable, key=lambda x: x[1], reverse=True)
min(iterable), max(iterable), sum(iterable)
abs(x), round(x, ndigits)
print(*objects, sep=" ", end="\n")
input("prompt: ")   # read from stdin
```
