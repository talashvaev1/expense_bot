import pyautogui
import time
import keyboard

print(pyautogui.position())
pyautogui.moveTo(775,1049,0.5)
pyautogui.click()
keyboard.write("Paint")
pyautogui.moveTo(743,269,0.5)
pyautogui.click()
time.sleep(2)
pyautogui.moveTo(549,225,0.5)
pyautogui.click()
time.sleep(1)


pyautogui.dragTo(779,500,1)
pyautogui.dragTo(775,600,1)
pyautogui.dragTo(875,600,1)
pyautogui.dragTo(875,500,1)
pyautogui.dragTo(775,500,1)
pyautogui.dragTo(775,600,1)






