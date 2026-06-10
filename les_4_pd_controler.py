import pymurapi as mur
import time

auv = mur.mur_init()

prev_time = 0
prev_error = 0

def clamp(v, v_max, v_min):
    if v>v_max:
        return v_max
    if v<v_min:
        return v_min
    return v
    
def keep_depth(value):
    global prev_line, prev_error
    # умножаем на 1000Ю чтоб было в миллисекундах
    current_time = int(round(time.time()*1000))
    
    error = auv.get_depth()-value
    
    power_2=0
    power_3=0
    power_value = error * 50
    diff_value = 5/(current_time - prev_time)*(error - prev_error)
    
    power_2 = clamp(power_value + diff_value, 100, -100)
    power_3 = clamp(power_value + diff_value, 100, -100)
    
    auv.set_motor_power(2, power_2)
    auv.set_motor_power(3, power_3)
    
while True:
    keep_depth(2)
    time.sleep(0.03)
