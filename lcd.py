from gpiozero import Button
from signal import pause
from LCD import LCD

lcd = LCD(2, 0x27, True)  # change 0x27 to 0x3F if that's where i2cdetect shows the screen

WATER_PER_TOUCH = 10      # percent added per touch
water = 0

def show_water():
    bars = round(water / 100 * 16)          # 16 characters across = full
    lcd.message(f"Water level {water:3d}%", 1)
    lcd.message("#" * bars, 2)

def touched():
    global water
    water = min(100, water + WATER_PER_TOUCH)
    print(f"Touched! Water level {water}%")
    show_water()

# Touch sensor on GPIO 17, high voltage = touched (same setup as touch.py)
touch_sensor = Button(17, pull_up=None, active_state=True)
touch_sensor.when_pressed = touched

show_water()              # start at 0%

try:
    pause()               # wait for touches
except KeyboardInterrupt:
    lcd.clear()
