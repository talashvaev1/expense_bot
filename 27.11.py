import tkinter as tk
import sqlite3
from tkinter import messagebox


connection = sqlite3.connect("password.db")
cursor = connection.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS base (
 login TEXT UNIQUE,
 password TEXT
)
''')

connection.commit()



def login_log(event):
    if entry_login.get() == 'Логин':
        entry_login.delete(0, tk.END)

def password_pass(event):
    if entry_pass.get() == "Пароль":
        entry_pass.delete(0, tk.END)

def password_placeholder_reap(event):
    if entry_pass_reap.get() == "Повтор пароля":
        entry_pass_reap.delete(0, tk.END)



def check():
    lg = entry_login.get()
    pw = entry_pass.get()
    pw2 = entry_pass_reap.get()


    if pw != pw2:
        messagebox.showerror("Ошибка", "Пароли не совпадают!")
        return


    if lg == "" or pw == "":
        messagebox.showerror("Ошибка", "Заполните все поля!")
        return


    cursor.execute("SELECT * FROM base WHERE login = ?", (lg,))
    if cursor.fetchone():
        messagebox.showerror("Ошибка", "Такой логин уже существует!")
        return


    cursor.execute("INSERT INTO base (login, password) VALUES (?, ?)", (lg, pw))
    connection.commit()

    messagebox.showinfo("Готово", "Успешно зарегистрировано!")
    print("Попадание в БД:", lg, pw)



root = tk.Tk()
root.title('Register Page')
root.geometry('250x250')

entry_login = tk.Entry(root)
entry_login.insert(0, 'Логин')
entry_login.bind('<FocusIn>', login_log)
entry_login.pack(padx=20, pady=10)

entry_pass = tk.Entry(root)
entry_pass.insert(0, 'Пароль')
entry_pass.bind('<FocusIn>', password_pass)
entry_pass.pack(padx=20, pady=10)

entry_pass_reap = tk.Entry(root)
entry_pass_reap.insert(0, 'Повтор пароля')
entry_pass_reap.bind('<FocusIn>', password_placeholder_reap)
entry_pass_reap.pack(padx=20, pady=10)

btn = tk.Button(root, text="OK", command=check)
btn.pack(pady=10)

root.mainloop()
