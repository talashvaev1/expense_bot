import tkinter as tk
from PIL import Image, ImageTk
import os

root = tk.Tk()
root.title("Calculator")
root.iconbitmap('Calcicion.ico')

# Загрузка фото
img = Image.open("apple.jpg")

# Задать размеры фото
img = img.resize((500, 400), Image.Resampling.LANCZOS)

# Перевод в ткинтер формат
tk_image = ImageTk.PhotoImage(img)

# Cоздай лэйбл и покажи фото
label = tk.Label(root, image=tk_image)
label.pack(padx=10, pady=10)


# Assign directory
print(os.path.abspath('images'))
directory = r"C:\Users\ЯРКУТАЗ\PycharmProjects\PythonProject\tkinter\images"

for name in os.listdir(directory):
    print(name)

root.mainloop()