import numpy as np


prices = np.genfromtxt("csv_files/Housing.csv",
            delimiter=",",
            skip_header=1,
            encoding='utf-8'
            )


x_1 = prices[:450,1]
y_1 = prices[:450,0]

n = len(x_1)


a = (n * np.sum(x_1 * y_1) - np.sum(x_1) * np.sum(y_1)) / \
    (n * np.sum(x_1**2) - (np.sum(x_1))**2)


b = (np.sum(y_1) - a * np.sum(x_1)) / n

print (a)
print (b)

x_remaining = prices[450:, 1]



y_pred = a * x_remaining + b
print(y_pred)


