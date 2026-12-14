"""
Plant robot: light + water -> linear actuator.
  - Touch sensor adds water, and water slowly drains.
  - Light is OK AND water above 50%  -> actuator extends all the way
  - Light not OK OR water 50% or less -> actuator retracts all the way
  - LCD shows the water level and what the plant is doing.

Wiring: relays IN1 = GPIO17 (extend), IN2 = GPIO27 (retract)
        photoresistor module DO = GPIO4
        touch sensor signal = GPIO26
        LCD1602 on I2C (SDA pin 3, SCL pin 5)
"""
import time
from gpiozero import Button, OutputDevice, DigitalInputDevice
from LCD import LCD

LIGHT_PIN = 4
TOUCH_PIN = 26
LIGHT_OK_WHEN = 1         # photoresistor value that means "light OK" (your code extended on 1)
LIGHT_STEADY_TIME = 2     # seconds the light must stay changed before the plant reacts
TRAVEL_TIME = 22          # seconds for a full stroke (+ margin)
WATER_PER_TOUCH = 10      # percent added per touch
DRAIN_PER_MIN = 10        # percent lost per minute (0 = never drains)

extend_relay = OutputDevice(17, active_high=False, initial_value=False)
retract_relay = OutputDevice(27, active_high=False, initial_value=False)
photoresistor = DigitalInputDevice(LIGHT_PIN)
touch_sensor = Button(TOUCH_PIN, pull_up=None, active_state=True)
lcd = LCD(2, 0x27, True)  # change 0x27 to 0x3F if needed

water = 0
last = time.monotonic()


def touched():
    # only change the number here; the main loop draws the LCD
    # (two threads writing to the LCD at once garbles it)
    global water
    water = min(100, water + WATER_PER_TOUCH)
    print(f"Touched! Water level {water:.0f}%")


def stop():
    extend_relay.off()
    retract_relay.off()


def start_moving(target):
    """Start a full stroke: 'extend' or 'retract'."""
    print(f"Actuator: {target}")
    stop()
    time.sleep(0.05)      # never both relays on at once
    (extend_relay if target == "extend" else retract_relay).on()


def show(light_ok, status):
    bars = round(water / 100 * 8)
    lcd.message(f"W[{'#' * bars}{' ' * (8 - bars)}]{water:3.0f}%", 1)
    lcd.message(f"{'Light' if light_ok else 'Dark '} {status}", 2)


touch_sensor.when_pressed = touched

light_ok = photoresistor.value == LIGHT_OK_WHEN
light_changed_at = None
target = None             # where the actuator is going / has gone
stop_at = 0

try:
    while True:
        now = time.monotonic()

        # --- water drains over time ---
        water = max(0, water - DRAIN_PER_MIN * (now - last) / 60)
        last = now

        # --- light: only accept a change once it has stayed changed for a bit ---
        reading = photoresistor.value == LIGHT_OK_WHEN
        if reading != light_ok:
            if light_changed_at is None:
                light_changed_at = now
            elif now - light_changed_at >= LIGHT_STEADY_TIME:
                light_ok = reading
                light_changed_at = None
                print("Light OK" if light_ok else "Too dark")
        else:
            light_changed_at = None

        # --- decide and move ---
        want = "extend" if (light_ok and water > 50) else "retract"
        if want != target:
            start_moving(want)
            target = want
            stop_at = now + TRAVEL_TIME
        if stop_at and now >= stop_at:
            stop()        # the actuator's limit switch has stopped it by now
            stop_at = 0

        status = ("going " if stop_at else "") + ("UP" if target == "extend" else "DOWN")
        show(light_ok, status)
        time.sleep(0.5)

except KeyboardInterrupt:
    print("Exit")
finally:
    stop()
    lcd.clear()
