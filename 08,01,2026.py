import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

scores = np.genfromtxt(
    "csv_files/world_population.csv",
    delimiter=",",
    skip_header=1,
    usecols=(5,),
    encoding="utf-8"
)

row_scores = scores[:5]

df = pd.read_csv("csv_files/world_population.csv")

names = df.columns[5,6]






plt.pie(
    row_scores,
    labels=names,
    autopct='%1.2f%%',  # проценты
    startangle=90       # поворот
)

plt.show()
plt.title("World Population")

