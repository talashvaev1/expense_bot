import matplotlib.pyplot as plt

x = [1, 2, 3, 4, 5]
y = [2, 4, 1, 3, 5]


plt.plot(
    x,              # данные по оси X (list, array)
    y,              # данные по оси Y (list, array)

    color='blue',   # цвет линии
    linestyle='-.',  # стиль линии: '-', '--', ':', '-.'
    linewidth=2,    # толщина линии

    marker='s',     # маркер точек: 'o', 's', '^', '*', etc.
    markersize=8,   # размер маркеров
    markerfacecolor='red',  # цвет маркера
    markeredgecolor='black',# цвет границы маркера

    alpha=0.8,      # прозрачность (0–1)
    label='Line A'  # подпись для легенды
)

plt.title("Line Chart")     # заголовок
plt.xlabel("X axis")        # подпись оси X
plt.ylabel("Y axis")        # подпись оси Y
plt.legend()                # показать легенду
plt.grid(True)              # сетка
plt.show()                  # показать график


names = ['A', 'B', 'C', 'D']
scores = [70, 85, 60, 90]

plt.bar(
    names,                  # позиции или названия столбцов (list / array / labels)
    scores,             # высота столбцов (числа)

    color='skyblue',    # цвет столбцов
    width=0.4,          # ширина столбцов (0–1)

    bottom=None,        # нижняя точка столбцов (для stacked bar)
    align='center',     # выравнивание: 'center' или 'edge'

    alpha=0.8,          # прозрачность (0–1)
    label='Data',       # подпись для легенды

    edgecolor='black',  # цвет границы столбцов
    linewidth=1,        # толщина границы

    hatch=None        # узор: '/', '\\', '|', '-', '+', 'x', 'o', '.'
)

plt.title("Bar Chart")          # заголовок графика
plt.xlabel("Categories")        # подпись оси X
plt.ylabel("Values")            # подпись оси Y
plt.legend()                    # показать легенду
plt.grid(axis='y')              # сетка только по оси Y
plt.show()                      # показать график