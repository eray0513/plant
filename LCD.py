import LCD1602

class LCD:
    def __init__(self, pi_rev=2, i2c_addr=0x27, backlight=True):
        LCD1602.setup(i2c_addr, backlight)

    def message(self, text, line=1):
        LCD1602.write(0, line - 1, str(text).ljust(16))

    def clear(self):
        LCD1602.clear()
