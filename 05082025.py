nums = [10, 20, 30, 40, 50, 60]
print(nums[0:3])
#2
print(nums[len(nums) - 2::])
#3
print(nums[1:6])
#4
print(nums[1:5])

#Task2
names = ["Ali", "Ainur", "Dana", "Samat", "Dias", "Karina"]
print(names[2])
#2
print(names[1:5])
#3
print(names)
#4
print(names[-3:])

name = "yarkin"
print(name)
name = name + ("bek")
print(name)


#Task 3
letters = ["a", "b", "c", "d", "e", "f", "g", "h"]
print(letters[1:8:2])
#2
print(letters[1:8])
#3
print(letters[8:0:-1])
#4
letters = letters[2:len(letters) - 2]
print(letters[::-1])


#task4
data = list(range(1, 21))
print(data[1:21:2])
#2
print(data[0:21:2])
#3
print(data[21:14:-1])