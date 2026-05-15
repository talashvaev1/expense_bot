import numpy as np


# 1. Данные
x1 = np.array([2, 4, 6, 8, 10, 3, 7, 9])          # часы подготовки
x2 = np.array([5, 6, 7, 8, 8, 5, 7, 9])           # сон
x3 = np.array([60, 70, 80, 90, 95, 65, 85, 95])   # посещаемость
x4 = np.array([0, 1, 2, 3, 4, 1, 3, 4])           # пробные тесты
y  = np.array([50, 60, 70, 85, 92, 55, 80, 95])

n = len(y)
Sx1, Sx2, Sx3, Sx4= np.sum(x1), np.sum(x2), np.sum(x3), np.sum(x4)
Sx1y, Sy, Sx2y, Sx3y, Sx4y = np.sum(x1*y),np.sum(y), np.sum(x2*y), np.sum(x3*y), np.sum(x4*y)
Sx1x1,  Sx1x2,   Sx1x3,  Sx1x4 = np.sum(x1*x1), np.sum(x1*x2), np.sum(x1*x3), np.sum(x1*x4)
Sx2x2,   Sx2x3,  Sx2x4 = np.sum(x2*x2), np.sum(x2*x3), np.sum(x2*x4)
Sx3x2, Sx3x3, Sx3x4 = np.sum(x3*x2), np.sum(x3*x3), np.sum(x3*x4)
Sx4x2,    Sx4x3,   Sx4x4 = np.sum(x4*x2), np.sum(x4*x3), np.sum(x4*x4)



A = np.array([
    [n,     Sx1,    Sx2,    Sx3,    Sx4],
    [Sx1,   Sx1x1,  Sx1x2,   Sx1x3,  Sx1x4],
    [Sx2,   Sx1x2,  Sx2x2,   Sx2x3,  Sx2x4],
    [Sx3,   Sx1x3,  Sx3x2,   Sx3x3,  Sx3x4],
    [Sx4,  Sx1x4,    Sx4x2,    Sx4x3,   Sx4x4]

    ])


B = np.array([Sy, Sx1y, Sx2y, Sx3y, Sx4y])

solution = np.linalg.solve(A, B)


b,  a1, a2, a3, a4 = solution


print('b  =', b)
print('a1  =', a1)
print('a2  =', a2)
print('a3  =', a3)
print('a4  =', a4)

my_ex = a1*x1 + a2*x2 + a3*x3 + a4*x4 + b
print('my_ex =', my_ex)

st_hours =  [2,5,7,4,3,5,3,2]
st_sleep = [4,5,3,6,7,5,6,5]
