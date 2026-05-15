import matplotlib.pyplot as plt


x = ['A','B','C']
y = [25, 30, 22]


plt.bar(
    x,
    y,

    color = 'blue',
    edgecolor = 'black',
    width=0.5,
    align='center',

    )

plt.xlabel('Классы')
plt.ylabel('Колтчество')
plt.grid(axis='y')


plt.show()



students = ['Anna','Igor','Maria','Sergey']
grades = [85,90,78,92]


students_1 = []
grades_1 = []

students_2 = []
grades_2 = []

for i in range(len(grades)):
    if grades[i] >= 80 and grades[i] < 90:
        students_1.append(students[i])
        grades_1.append(grades[i])
    elif grades[i] >= 90 and grades[i] < 100:
        students_2.append(students[i])
        grades_2.append(grades[i])

plt.bar(students_1,grades, color='blue', width=0.2, bottom=None, align='center', alpha=0.8)
plt.bar(students_2,grades_2, color='green',width=0.2, bottom=None, align='center', alpha=0.8, label='Grades', edgecolor='black',linewidth=1,hatch=None)
plt.xlabel('Students')
plt.ylabel('Grades')
plt.grid(axis='y')
plt.show()



words = ["python", "data", "science", "machine"]
words_1 = []

