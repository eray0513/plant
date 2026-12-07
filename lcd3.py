"""
Minimal driver for a 16x2 LCD with a PCF8574 I2C backpack (the common blue/green LCD1602 I2C).
Usage:
    import LCD1602
    LCD1602.setup()              # finds the screen at 0x27 or 0x3F
    LCD1602.write(0, 0, "Hello")  # column, row, text
    LCD1602.clear()
"""
import time
import smbus

_bus = smbus.SMBus(1)
_address = None
_backlight = 0x08

# PCF8574 pins: P0=RS, P1=RW, P2=EN, P3=backlight, P4-P7=D4-D7
_RS = 0x01
_EN = 0x04


def _write_byte(data):
    _bus.write_byte(_address, data | _backlight)


def _pulse(data):
    _write_byte(data | _EN)
    time.sleep(0.0005)
    _write_byte(data & ~_EN)
    time.sleep(0.0001)


def _send(value, mode):
    """Send one byte as two 4-bit halves. mode = 0 for a command, _RS for a character."""
    _pulse((value & 0xF0) | mode)
    _pulse(((value << 4) & 0xF0) | mode)


def _command(cmd):
    _send(cmd, 0)


def setup(addr=None, backlight=True):
    """Start the screen. If addr is None, try the two usual addresses."""
    global _address, _backlight
    _backlight = 0x08 if backlight else 0x00
    for a in ([addr] if addr else [0x27, 0x3F]):
        try:
            _bus.write_byte(a, _backlight)
            _address = a
            break
        except OSError:
            continue
    if _address is None:
        raise OSError("LCD1602 not found at 0x27 or 0x3F - check wiring and run: i2cdetect -y 1")

    time.sleep(0.05)
    _command(0x33)   # initialise
    _command(0x32)   # switch to 4-bit mode
    _command(0x28)   # 2 lines, 5x8 font
    _command(0x0C)   # display on, no cursor
    _command(0x06)   # move cursor right after each character
    clear()


def clear():
    _command(0x01)
    time.sleep(0.002)


def write(col, row, text):
    """Write text starting at column 0-15, row 0-1."""
    col = max(0, min(col, 15))
    row = max(0, min(row, 1))
    _command(0x80 | (col + 0x40 * row))
    for ch in str(text)[:16 - col]:
        _send(ord(ch), _RS)


def backlight(on):
    global _backlight
    _backlight = 0x08 if on else 0x00
    _write_byte(0)


def create_char(location, pattern):
    """Store a custom character (location 0-7, pattern = 8 rows of 5 bits)."""
    _command(0x40 | ((location & 0x07) << 3))
    for row in pattern:
        _send(row, _RS)
