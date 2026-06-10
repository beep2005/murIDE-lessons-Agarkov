import pymurapi as mur
import time


auv = mur.mur_init()


def clamp(v, v_max, v_min):
    if v>v_max:
        return v_max
    if v<v_min:
        return v_min
    return v

class PD(object):
    _kp = 0
    _kd = 0
    _prev_error = 0
    _timestamp = 0
    
    def __init__(self):
        pass
    
    def set_p_gain(self, value):
        self._kp = value
        
    def set_d_gain(self, value):
        self._kd = value
    
    def process(self, error):
        timestamp = int(round(time.time() * 1000)) # время в миллисекундах
        output = self._kp * error + self._kd / (timestamp - self._timestamp) * (error - self._prev_error)# выходное усиление
        self._timestamp = timestamp
        self._prev_error = error
        return output
        
        
def keep_depth(depth_to_set):
    try:
        error = auv.get_depth() - depth_to_set
        output = keep_depth.regulator.process(error)
        output = clamp(output, 100, -100)
        auv.set_motor_power(2, output)
        auv.set_motor_power(3, output)
    except AttributeError:
        keep_depth.regulator = PD()
        keep_depth.regulator.set_p_gain(50)
        keep_depth.regulator.set_d_gain(5)
    
    
def keep_yaw(yaw_to_set, speed):
    def clamp_to180(angle):
        if angle>180:
            return angle-360
        if angle<-180:
            return angle+360
        return angle
    try:
        error = auv.get_yaw() - yaw_to_set
        output = clamp_to180(error)
        output = keep_yaw.regulator.process(error)
        auv.set_motor_power(0, clamp((speed-output), 100, -100))
        auv.set_motor_power(1, clamp((speed+output), 100, -100))
    except AttributeError:
        keep_yaw.regulator = PD()
        keep_yaw.regulator.set_p_gain(0.3)
        keep_yaw.regulator.set_d_gain(0.5)
    
while True:
    keep_depth(2)
    keep_yaw(60, 90)
    time.sleep(0.03)
    
