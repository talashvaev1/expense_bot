import pyautogui
import keyboard
import time


print (pyautogui.position())
pyautogui.moveTo(1158,1042,1)
pyautogui.click()
pyautogui.moveTo(924,275,1)
pyautogui.click()
if pyautogui.pixel(609,307):
        keyboard.press('space')
        while
