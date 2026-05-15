import turtle
import pyttsx3

# Инициализация синтезатора речи
user = pyttsx3.init()
voices = user.getProperty('voices')
user.setProperty('voice', voices[1].id)  # 0 - мужской, 1 - женский (зависит от системы)

# Запрос фигуры
shape = input("Введите фигуру (square, triangle, circle): ")

t = turtle.Turtle()

if shape == "square":
    user.say("Рисуем квадрат")
    for j in range(4):
        t.forward(100)
        t.left(90)
    user.runAndWait()

elif shape == "triangle":
    user.say("Рисуем треугольник")
    for j in range(3):
        t.forward(100)
        t.left(120)
    user.runAndWait()

elif shape == "circle":
    user.say("Шымкент это место где можно жить реально и кайфовть")
    t.circle(100)
    user.runAndWait()

turtle.done()
