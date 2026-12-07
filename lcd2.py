import time
import LCD1602


LCD1602.setup()          # finds the screen at 0x27 or 0x3F

# Custom characters 1-7: the top k pixel rows are white, the rest blank (blue)
for k in range(1, 8):
    LCD1602.create_char(k, [0b11111] * k + [0] * (8 - k))

FULL = chr(255)          # built-in solid white block
EMPTY = " "              # blank = blue backlight = water

def cell(white_rows):
    """Character for one cell with this many white pixel rows (0-8) at the top."""
    if white_rows <= 0:
        return EMPTY
    if white_rows >= 8:
        return FULL
    return chr(white_rows)

def show_water(level):
    """level = pixel rows of water from the bottom, 0 (empty) to 16 (full)."""
    white = 16 - level
    top = cell(min(8, white))
    bottom = cell(max(0, white - 8))
    LCD1602.write(0, 0, top * 16)
    LCD1602.write(0, 1, bottom * 16)

try:
    show_water(0)        # start all white
    time.sleep(1)
    for level in range(0, 17):
        show_water(level)
        time.sleep(0.3)
    time.sleep(3)
finally:
    LCD1602.clear()
def create_char(location, pattern):
    """Store a custom character (location 0-7, pattern = 8 rows of 5 bits)."""
    _command(0x40 | ((location & 0x07) << 3))
    for row in pattern:
        _send(row, _RS)
