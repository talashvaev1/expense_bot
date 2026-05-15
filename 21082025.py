class Car :
    def __init__(self,brand,model,year):
        self.brand = brand
        self.model = model
        self.year = year
        wheels = 4
    def display_info(self):
        print(self.brand, self.model, self.year)
c1 = Car("Tayota", "Carolla", 2014)
c2= Car("Tesla", "Model 3", 2014)
c1.display_info()
c2.display_info()
Car.wheels = 6




#2
class Student:
    school_name = "International"
    def __init__(self,name,grade):
        self.name = name
        self.grade = grade
    def introduce(self):
        print (f"Приевет я {self.name} учусь в школе {Student.school_name} мой клас {self.grade} ")
    def change_school(cls,new_name):
        Student.school_name = new_name
s1 = Student("James",9)
s2= Student("ML",10)
s1.introduce()
s2.introduce()
s1.change_school("Oxford School")
s2.change_school("Oxford School")
s1.introduce()
s2.introduce()



#3
class Animals:
    def __init__(self,name):
        self = name
    def speak(self):
        print(self.name)
class Dog(Animals):
    def __init__(self,name):
        super().__init__(name)
    def speak(self):
        print()
class Cat(Animals):
    def __init__(self,name):
        super().__init__(name)
    def speak(self):
        print()


