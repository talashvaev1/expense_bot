import tkinter as tk
import sqlite3
from tkinter import messagebox

password = "1234.Asdf"

connection = sqlite3.connect("password.db")
cursor = connection.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS base (
 login TEXT,
 password TEXT
)
''')

connection.commit()


def login_placeholder(event):
    if entry_login.get() == 'Логин':
        entry_login.delete(0, tk.END)

def password_placeholder(event):
    if entry_pass.get() == "Пароль":
        entry_pass.delete(0, tk.END)



def check():
    lg = entry_login.get()
    pw = entry_pass.get()
    cursor.execute("SELECT * FROM base WHERE login = ? AND password = ?", (lg, pw))
    result = cursor.fetchone()
    if result:
        print("Верно")
        messagebox.showinfo("Успешно!", "Вы успешно вошли на аккаунт!")
    else:
        print("Неверно")

root = tk.Tk()
root.title('Login Page')
root.geometry('200x200')

entry_login = tk.Entry(root)
entry_login.insert(0, 'Логин')
entry_login.bind('<FocusIn>', login_placeholder)
entry_login.pack(padx=10, pady=10)

entry_pass = tk.Entry(root)
entry_pass.insert(0, 'Пароль')
entry_pass.bind('<FocusIn>', password_placeholder)
entry_pass.pack(padx=10, pady=10)



btn = tk.Button(root, text="OK", command=check)
btn.pack(pady=10)

root.mainloop()
