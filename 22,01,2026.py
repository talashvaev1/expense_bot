import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.externals.array_api_compat.torch import maximum

friends_ages = pd.Series([15, 14, 15,11,14], index=['Jamshid', 'Ayqin', 'Daniar','Arman','Asil'])
print (friends_ages)
print (friends_ages.shape)


scores = pd.Series([78, 98, 83], index=['Jamshid', 'Ayqin', 'Alisher'])
print (scores['Ayqin'])
print (scores.iloc[1:])
scores.index = ['Student1', 'Student2', 'Student3']
print(scores)

print(friends_ages.head(3))
print(friends_ages.tail(2))

print(scores.mean())
print(scores.describe(maximum))