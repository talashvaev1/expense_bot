from sympy.categories.baseclasses import Class


class People:
    def __init__(self, name, surname, age, gender, nationality, phone_number):
        self.name = name
        self.surname = surname
        self.age = age
        self.gender = gender
        self.nationality = nationality
        self.phone_number = phone_number

    def get_name(self):
        return self.name
    def get_surname(self):
        return self.surname
    def get_age(self):
        return self.age
    def get_gender(self):
        return self.gender
    def get_nationality(self):
        return self.nationality
    def get_phone_number(self):
        return self.phone_number

    def set_name(self, new_name):
        self.name = new_name
    def set_surname(self, new_surname):
        self.surname = new_surname
    def set_age(self, new_age):
        self.age = new_age
    def set_gender(self, new_gender):
        self.gender = new_gender
    def set_nationality(self, new_nationality):
        self.nationality = new_nationality
    def set_phone_number(self, new_phone_number):
        self.phone_number = new_phone_number

    def print_info(self):
        print("My name is " + self.name + "and my surname is " + self.surname)

p1 = People(name ="Yarkinbek", surname = "Narkulov", age=22, gender="M", nationality="Kazakhstan", phone_number="+7784006045")
p1.print_info()
p2 = People(name="Jamshid " , surname = "Talashvaev" , age=14 , gender="M" , nationality="Kazakhstan",phone_number="+7765447356")
p2.print_info()


class Greater:
    def __init__(self,name):
        self.name = name
    def say_hello(self):
        print(f"Hello  {self.name}!")
g1 = Greater(name="Jamshid")
g1.say_hello()

#task 2
class Calculator:
    def __init__(self, a,b):
        self.a = a
        self.b = b
    def pow(self):
        return self.a ** self.b
    def sum(self):
        return self.a + self.b
    def sub(self):
        return self.a - self.b
k1 = Calculator(1,2)


# Task 3
class Counter:
    def __init__(self):
        self.count = 0
    def increment(self):
        self.count += 1
    def reset(self):
        self.count = 0
    def get_count(self):
        return self.count

c1 = Counter()
for i in range(600000):
    c1.increment()
print(c1.get_count())
c1.reset()
print(c1.get_count())


# Task 4
class BankAccount:
    def __init__(self, owner, balance, account_number):
        self.owner = owner
        self.balance = balance
        self.account_number = account_number
    def deposit(self, amount):
        if amount < 0:
            raise ValueError("Deposit amount cannot be negative")
        self.balance += amount
    def withdraw(self, amount):
        if self.balance >= amount:
            self.balance -= amount
        else:
            print("You don't have enough money!")
    def transfer(self, amount, account):
        self.withdraw(amount)
        account.deposit(amount)
    def get_balance(self):
        return self.balance
    def print_info(self):
        print("Bank Account Information")
        print("Owner: " + self.owner)
        print("Balance: " + str(self.balance))
        print("Account Number: " + str(self.account_number))

b1 = BankAccount("Yarkinbek", 1000, "4400 4302")
b1.print_info()
b1.deposit(100)
b1.print_info()
b1.withdraw(300)
b1.print_info()

b2 = BankAccount("Oybek", 4000, "4400 4102")
b2.print_info()
b2.transfer(200, b1)
b2.print_info()

b1.print_info()