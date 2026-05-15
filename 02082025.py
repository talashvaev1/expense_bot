#task 1
'''
import time
first_list = []
user = int(input("Enter time "))
time.sleep(user)
print("Время вышло")
'''

#task 2
'''
import random
count = 0
for i in range(100):
    first = random.randint(1, 6)
    second = random.randint(1, 6)
    result = first + second
    if result == 7 or result == 11:
        count += 1
print(count)
'''

#task 3
'''
import random
import time
first_time = time.time()
sec_number = random.randint(1, 100)
while True:
    user = int(input("Enter a number: "))
    if user < sec_number:
        print("Больше")
    elif user > sec_number:
        print("Меньше")
    else:
        second_time = time.time()
        print(second_time - first_time)
        print("Поздравляем вы нашли")
'''


#task 4
import turtle
import random
import time

symbols = ['🍒', '🍋', '💎', '🔔', '⭐']
balance = 100000000
bet = 1000
result = ['', '', '']


screen = turtle.Screen()
screen.title("Слот-машина")
screen.bgcolor("black")
screen.setup(width=600, height=400)


pen_info = turtle.Turtle()
pen_info.hideturtle()
pen_info.color("white")
pen_info.penup()

slot_display = [turtle.Turtle() for _ in range(3)]
for i, t in enumerate(slot_display):
    t.hideturtle()
    t.color("white")
    t.penup()
    t.goto(-100 + i * 100, 30)
    t.write("?", align="center", font=("Arial", 40, "bold"))


border = turtle.Turtle()
border.hideturtle()
border.color("white")
border.pensize(3)
border.penup()

def draw_main_box():
    border.clear()
    border.goto(-170, 90)
    border.pendown()
    for _ in range(2):
        border.forward(340)
        border.right(90)
        border.forward(120)
        border.right(90)
    border.penup()

def update_info(message="Нажми ПРОБЕЛ чтобы крутить"):
    pen_info.clear()
    pen_info.goto(0, 150)
    pen_info.write(f"Баланс: {balance} монет", align="center", font=("Arial", 14, "bold"))
    pen_info.goto(0, 120)
    pen_info.write(f"Ставка: {bet}  (↑ / ↓)", align="center", font=("Arial", 12, "normal"))
    pen_info.goto(0, -130)
    pen_info.write(message, align="center", font=("Arial", 12, "normal"))

def spin():
    global balance, result

    if balance < bet:
        update_info("Недостаточно монет.")
        return

    balance -= bet
    update_info("Крутим...")

    for _ in range(10):
        temp = [random.choice(symbols) for _ in range(3)]
        for i in range(3):
            slot_display[i].clear()
            slot_display[i].write(temp[i], align="center", font=("Arial", 40, "bold"))
        screen.update()
        time.sleep(0.1)

    result = [random.choice(symbols) for _ in range(3)]
    for i in range(3):
        slot_display[i].clear()
        slot_display[i].write(result[i], align="center", font=("Arial", 40, "bold"))

    win = 0
    if result[0] == result[1] == result[2]:
        if result[0] == '🍋':
            win = bet * 3
            update_info("Три лимона! x3")
        else:
            win = bet * 2
            update_info("Три одинаковых! x2")
    elif result[0] == result[1] or result[1] == result[2] or result[0] == result[2]:
        win = bet * 2
        update_info("Два совпадения! x2")
    else:
        update_info("Попробуй снова.")

    balance += win
    if balance <= 0:
        update_info("Баланс 0. Игра окончена.")
    draw_main_box()
    screen.update()

def increase_bet():
    global bet
    if bet + 10 <= balance:
        bet += 10
        update_info()

def decrease_bet():
    global bet
    if bet - 10 > 0:
        bet -= 10
        update_info()

screen.listen()
screen.onkey(spin, "space")
screen.onkey(increase_bet, "Up")
screen.onkey(decrease_bet, "Down")


draw_main_box()
update_info()
screen.mainloop()





