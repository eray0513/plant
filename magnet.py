from sense_hat import SenseHat
import time
sense = SenseHat()
sense.clear()

blue = (70,130,180)


def strength():
	m = sense.get_compass_raw()
	return (m["x"]**2 + m["y"]**2 + m["z"]**2) ** 0.5

for i in range(10):
	strength()
normal = strength()

filled = False
while True:
	magnet = abs(strength() - normal) > 50
	
	if magnet and not filled:

#sense.set_pixel(4,6,blue)
		for y in range(7,-1,-1):
			for x in range(8):
				sense.set_pixel(x,y,70,130,180)
			time.sleep(.5)
		filled = True
	elif not magnet and filled:
		sense.clear()
		filled = False

	time.sleep(0.1) 
