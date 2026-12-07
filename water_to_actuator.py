"""
Water level -> linear actuator test.
  - Touch sensor adds water, and water slowly drains.
  - Water above 50%  -> actuator extends all the way (plant UP)
  - Water 50% or less -> actuator retracts all the way (plant DOWN)
  - LCD shows the water level.

Wiring: relays IN1 = GPIO17 (extend), IN2 = GPIO27 (retract)
        touch sensor signal = GPIO26 (moved off GPIO17, which the relay uses)
"""
import time
from gpiozero import Button, OutputDevice
from LCD import LCD

TOUCH_PIN = 26
TRAVEL_TIME = 22          # seconds for a full stroke (+ margin)
WATER_PER_TOUCH = 10      # percent added per touch
DRAIN_PER_MIN = 10        # percent lost per minute (0 = never drains)

extend_relay = OutputDevice(17, active_high=False, initial_value=False)
retract_relay = OutputDevice(27, active_high=False, initial_value=False)
touch_sensor = Button(TOUCH_PIN, pull_up=None, active_state=True)
lcd = LCD(2, 0x27, True)  # change 0x27 to 0x3F if needed

water = 0
position = None           # unknown at startup


def show_water():
    bars = round(water / 100 * 16)
    lcd.message(f"Water level {water:3.0f}%", 1)
    lcd.message("#" * bars, 2)


def touched():
    global water
    water = min(100, water + WATER_PER_TOUCH)
    print(f"Touched! Water level {water:.0f}%")
    # the main loop redraws the LCD (two threads writing at once garbles it)


def stop():
    extend_relay.off()
    retract_relay.off()


def update_water():
    global water, last
    now = time.monotonic()
    water = max(0, water - DRAIN_PER_MIN * (now - last) / 60)
    last = now


def move(target):
    """Run the actuator a full stroke up (extend) or down (retract)."""
    print(f"Moving {target.upper()}...")
    stop()
    time.sleep(0.05)      # never both relays on at once
    (extend_relay if target == "up" else retract_relay).on()
    end = time.monotonic() + TRAVEL_TIME
    while time.monotonic() < end:   # keep the screen updated while moving
        update_water()
        show_water()
        time.sleep(0.5)
    stop()
    print(f"Plant is {target.upper()}")


touch_sensor.when_pressed = touched
show_water()
last = time.monotonic()

try:
    while True:
        update_water()
        target = "up" if water > 50 else "down"
        if target != position:
            move(target)
            position = target

        show_water()
        time.sleep(0.5)
except KeyboardInterrupt:
    print("Exit")
finally:
    stop()
    lcd.clear()
