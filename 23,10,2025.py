import sqlite3
import os

connection = sqlite3.connect("my_database.db")
cursor = connection.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS students (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 name TEXT,
 age INTEGER, 
 grade TEXT
)
''')

connection.commit()

cursor.execute('''
INSERT INTO students(name, age, grade) VALUES 
('Jamshid', 15, '5'),
('Yarkin', 22, '4'),
('Ayqin', 15, '5')
''')

connection.commit()


cursor.execute('''
SELECT * FROM students
''')

cursor.fetchall()

connection.commit()

cursor.execute('''
''')
print(os.path.abspath('my_database.db'))