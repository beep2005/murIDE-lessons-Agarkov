import pymurapi as mur
from time import sleep

auv = mur.mur_init()

def clamp(v, v_max, v_min):
    if v>v_max:
        return v_max
    if v<v_min:
        return v_min
    return v
    
def keep_depth(value):
    error = auv.get_depth()-value
    
    power_2=0
    power_3=0
    power_value = error * 30
    
    power_2 = clamp(power_value, 100, -100)
    power_3 = clamp(power_value, 100, -100)
    
    auv.set_motor_power(2, power_2)
    auv.set_motor_power(3, power_3)
    
while True:
    keep_depth(2)
    sleep(0.03)
