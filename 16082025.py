# OOP (Object Oriented Programming)

# 1. Inheritance (Наследование)
class Animal():
    def __init__(self, name, age, id):  # dunder method
        self.name = name  # public attribute
        self.age = age
        self.__id = id  # private attribute

    def eat(self):
        print(f"Animal {self.name} is eating.")

    def print_id(self):
        print(f"{self.__id}")


class Dog(Animal):
    def bark(self):
        print(f"{self.name} is barking.")


class Cat(Animal):
    def myau(self):
        print(f"{self.name} is myau dep tur.")


d1 = Dog("Sharik", 4, 4400)
d1.eat()
d1.bark()
d1.print_id()

print(d1.name)
print(d1.age)

# 2. Encapsulation (Энкапсуляция)
