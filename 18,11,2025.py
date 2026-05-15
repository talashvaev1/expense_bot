import math
import tkinter as tk

root = tk.Tk()
root.title('Calculator')

operation = ''

root.iconbitmap('Calcicon.ico')

first = 0
second = 0

def addition():
    global first
    global operation
    operation = '+'
    first = int(entry.get())
    entry.delete(0, tk.END)

def ans():
    global second
    global operation
    global first
    second = int(entry.get())
    entry.delete(0, tk.END)
    if operation == '+':
        entry.insert(tk.END, str(first + second))
    elif operation == '-':
        entry.insert(tk.END, str(first - second))
    elif operation == '*':
        entry.insert(tk.END, str(first * second))
    elif operation == '/':
        entry.insert(tk.END, str(first / second))


def division():
    global first
    global operation
    operation = '/'
    first = int(entry.get())
    entry.delete(0, tk.END)



def minus():
    global first
    global operation
    operation = '-'
    first = int(entry.get())
    entry.delete(0, tk.END)


def multiplication():
    global first
    global operation
    operation = '*'
    first = int(entry.get())
    entry.delete(0, tk.END)



entry = tk.Entry(
    root, font=('Arial', 16),
    fg='black', bg='white',
    width=25, justify="left", bd=3
)
entry.grid(row=0, column=0, columnspan=3, padx=10, pady=10)

button1 = tk.Button(root, text='1', width=10, fg='red', bg='white',
                    command=lambda: entry.insert(tk.END, '1'))
button2 = tk.Button(root, text='2', width=10, fg='red', bg='white',
                    command=lambda: entry.insert(tk.END, '2'))
button3 = tk.Button(root, text='3', width=10, fg='red', bg='white',
                    command=lambda: entry.insert(tk.END, '3'))
button4 = tk.Button(root, text='4', width=10, fg='red', bg='white',
                    command=lambda: entry.insert(tk.END, '4'))
button5 = tk.Button(root, text='5', width=10, fg='red', bg='white',
                    command=lambda: entry.insert(tk.END, '5'))
button6 = tk.Button(root, text='6', width=10, fg='red', bg='white',
                    command=lambda: entry.insert(tk.END, '6'))
button7 = tk.Button(root, text='7', width=10, fg='red', bg='white',
                    command=lambda: entry.insert(tk.END, '7'))
button8 = tk.Button(root, text='8', width=10, fg='red', bg='white',
                    command=lambda: entry.insert(tk.END, '8'))
button9 = tk.Button(root, text='9', width=10, fg='red', bg='white',
                    command=lambda: entry.insert(tk.END, '9'))

button0 = tk.Button(root, text='0', width=10, fg='red', bg='white',
                    command=lambda: entry.insert(tk.END, '0'))

btn = tk.Button(root, text='+', width=10, fg='red', bg='white', command=addition)

btn_clear = tk.Button(root, text='C', width=10, fg='red', bg='white',
                      command=lambda: entry.delete(0, tk.END))
btn_minus = tk.Button(root, text='-', width=10, fg='red', bg='white',
                      command=minus)
btn_division = tk.Button(root, text='/', width=10, fg='red', bg='white',
                         command=division)
btn_multiplication = tk.Button(root, text='*', width=10, fg='red', bg='white',
                        command=multiplication)
btn_ans = tk.Button(root, text='=', width=20, fg='red', bg='white',
                    command=ans)

button1.grid(row=3, column=2)
button2.grid(row=3, column=1)
button3.grid(row=3, column=0)

button4.grid(row=2, column=2)
button5.grid(row=2, column=1)
button6.grid(row=2, column=0)

button7.grid(row=1, column=2)
button8.grid(row=1, column=1)
button9.grid(row=1, column=0)

button0.grid(row=4, column=0)
btn.grid(row=4, column=1)
btn_clear.grid(row=4, column=2)
btn_minus.grid(row=5, column=1)
btn_division.grid(row=5, column=0)
btn_multiplication.grid(row=5, column=2)
btn_ans.grid(row=6, column=1)


for name in os.listdir(directory):
    print(name)

root.mainloop()
