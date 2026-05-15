
a = int(input("First number:"))
b = input("Second char:")
c = int(input("Third number:"))

if b == "+":
    print(a + c)
elif b == "-":
    print(a - c)
elif b == "*":
    print(a * c)
elif b == "/":
    print(a / c)
else:
    print("Invalid operator")

