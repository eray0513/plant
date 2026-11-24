from sense_hat import SenseHat
import time

sense = SenseHat()
start = sense.get_accelerometer_raw()

blue =(70,130,180)

blank = (0,0,0)

while True:
#	now = sense.get_accelerometer_raw()
#	change = sum(abs(now[k]-start[k]) for k in "xyz")
#	if change >  .3:
#		sense.clear(blue)
#		time.sleep(.5)
	else:
		sense.clear()
