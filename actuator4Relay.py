from gpiozero import OutputDevice
from time import sleep

r1 = OutputDevice(17, active_high=False, initial_value=False) #extend
r2 = OutputDevice(27, active_high=False, initial_value=False) #retract

def stop(): r1.off(); r2.off()
def extend(): r2.off(); sleep(0.05); r1.on()
def retract(): r1.off(); sleep(0.05); r2.on()

extend();
sleep(20);
stop();
sleep(1);
retract();
sleep(20);
stop();
