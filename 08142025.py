import random
import string
from turtledemo.penrose import start


class randomPassword:
    def __init__(self, length):
        self.length = length

    def generate_password(self):
        symbols = string.ascii_letters + string.digits + string.punctuation
        password = ''
        for i in range(self.length):
            password += random.choice(symbols)
        return password

random_passwords = []
for i in range(5):
    random_passwords.append(randomPassword(random.randint(1, 10)).generate_password())
print(random_passwords)



class Car:
    def __init__(self, color, brand, speed):
        self.color = color
        self.brand = brand
        self.speed = speed
    def start(self):
        print("Машина поехала")
    def stop(self):
        print("Машина остановилась")
    def speed_up(self,amount):
        print("км/ч увеличивается на" + str(amount))
    def speed_down(self, amount):
        print("км/ч уменшивается на " + str(amount))
c11 = Car("red", brand="BMW", speed=40)
c12 = Car("green", brand="BMW", speed=60)
c13 = Car("blue", brand="BMW", speed=50)
c13.speed_up(100)
c11.start()
c12.stop()



class Product:
    def __init__(self, name, price, quantity):
        self.name = name
        self.price = price
        self.quantity = quantity
    class Store:
        def __init__(self, product):
            self.product = product
        def add_product(self, product):
            self.product += product
        def buy_product(self, name , quantity):
            self.name += name
            self.quantity += quantity
        def show_products (self):
            print("напитки (10), колбаса(9), звачки (4) , и другие ")
