import pyautogui
import time
import keyboard


print (pyautogui.position())

pyautogui.moveTo(1163,1067,1)
pyautogui.click()
pyautogui.moveTo(419,661,1)
pyautogui.click()
time.sleep(2)
pyautogui.moveTo(1630,342,1)
pyautogui.click()
time.sleep(2)
pyautogui.scroll(-400)
pyautogui.moveTo(304,764,1)
pyautogui.click()
keyboard.write('ooo GOOD!')
pyautogui.moveTo(1183,910,1)
pyautogui.click()
pyautogui.pixel(200, 500)
