import tkinter as tk
import sqlite3
from tkinter import messagebox

connection = sqlite3.connect("password.db")
cursor = connection.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    login TEXT,
    name TEXT,
    quantity INTEGER,
    price REAL,
    time TEXT DEFAULT "Не Готова"
)
''')
connection.commit()



menu = [
    ("CocaCola 0,5", 500),
    ("Pepsi 0,5", 480),
    ("Burger Classic", 990),
    ("Burger Cheese", 1150),
    ("Pizza Margherita", 1800),
    ("Fries Small", 350),
    ("Ice Cream Vanilla", 400),
    ("Coffee Latte", 450)
]

root = tk.Tk()
root.title("Menu Page")
root.geometry("300x300")
root.resizable(False, False)

tk.Label(root, text="Название").grid(row=0, column=0, padx=5, pady=5)
tk.Label(root, text="Цена").grid(row=0, column=1, padx=5, pady=5)
tk.Label(root, text="Кол-во").grid(row=0, column=2, padx=5, pady=5)

entry_list = []

for i, (name, price) in enumerate(menu):
    tk.Label(root, text=name).grid(row=i+1, column=0, sticky="w", padx=5, pady=5)
    tk.Label(root, text=price).grid(row=i+1, column=1, padx=5, pady=5)

    entry = tk.Entry(root, width=4)
    entry.grid(row=i+1, column=2, padx=5)
    entry.insert(0, "0")

    entry_list.append(entry)

def chek():
    items = []

    for (name, price), entry in zip(menu, entry_list):
        q = int(entry.get())
        if q > 0:
            items.append((name, q, price))

    if items:
        cursor.executemany(
            "INSERT INTO orders (name, quantity, price) VALUES (?, ?, ?)",
            items
        )
        connection.commit()
        messagebox.showinfo("OK", "Заказ сохранён!")
    else:
        messagebox.showwarning("Ошибка", "Вы не выбрали товары!")

btn = tk.Button(root, text="Сохранить заказ", command=chek)
btn.grid(row=len(menu)+1, column=1, pady=10)

root.mainloop()
