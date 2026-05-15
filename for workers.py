import tkinter as tk
import sqlite3
from tkinter import messagebox

connection = sqlite3.connect("password.db")
cursor = connection.cursor()

def chek():
    order_id = entry_pass.get()
    if not order_id.isdigit():
        messagebox.showerror("Ошибка", "Введите ID цифрами")
        return

    cursor.execute("UPDATE orders SET status=? WHERE id=?", ("Готов", order_id))
    connection.commit()
    messagebox.showinfo("OK", "Статус обновлён")

def id_chek(event):
    if entry_pass.get() == "id":
        entry_pass.delete(0, tk.END)

root = tk.Tk()
root.title("Menu Page")
root.geometry("300x300")
root.resizable(False, False)

entry_pass = tk.Entry(root, width=4)
entry_pass.insert(0, 'id')
entry_pass.bind("<FocusIn>", id_chek)
entry_pass.pack(padx=10, pady=10)

btn = tk.Button(root, text="Заказ Готов", command=chek, bg="green")
btn.pack(padx=10, pady=10)

root.mainloop()
