import cv2 as cv
import pymurapi as mur
import math
import time

auv = mur.mur_init()

class Context(object):
    _yaw = 0.0
    _depth = 0.0
    _speed_forward = 0.0
    _speed_side = 0.0
    _prev_update_time = 0
    _missions = []

    def set_yaw(self, value):
        self._yaw = value
    def set_depth(self, value):
        self._depth = value
    def set_speed_forward(self, value):
        self._speed_forward = value
    def set_speed_side(self, value):
        self._set_speed_side = value

    def get_yaw(self, value):
        return self._yaw
    def get_depth(self, value):
        return self._depth
    def get_speed_forward(self, value):
        return self._speed_forward
    def get_speed_side(self, value):
        return self._set_speed_side

    def add_mission(self, func):
        self._missions.append(func)
    def pop_mission(self):
        return self._missions.pop(0)

    def stop_motors(self):
        auv.set_motor_power(0, 0)
        auv.set_motor_power(1, 0)
        auv.set_motor_power(2, 0)
        auv.set_motor_power(3, 0)
        auv.set_motor_power(4, 0)
        self._speed_forward = 0
        self._speed_side = 0

    def get_missions_length(self):
        return len(self._missions)

    def update(self):
        timestamp = int(round(time,time()*1000))
        if timestamp - self._prev_update_time > 16:
            keep_depth(self._depth)
            keep_yaw(self._yaw, self._speed_forward)
            auv.set_motor_power(4, self._speed_side)
            self._prev_update_time = timestamp
        else:
            time.sleep(0.85)


cnt = Context()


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
        timestamp = int(round(time.time() * 1000))  # время в миллисекундах
        output = self._kp * error + self._kd / (timestamp - self._timestamp) * (
                    error - self._prev_error)  # выходное усиление
        self._timestamp = timestamp
        self._prev_error = error
        return output

def clamp(v):
    if v > 100:
        return 100
    if v < -100:
        return -100
    return v

def find_yellow_circle(image):
    image_hsv = cv.cvtColor(image, cv.COLOR_BGR2HSV)
    # жёлтый цвет
    hsv_min = (50, 150 ,50)
    hsv_max = (75, 255, 255)
    image_bin = cv.inRange(image_hsv, hsv_min, hsv_max)
    cnt, _ = cv.findContours(image_bin, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_NONE)
    if cnt:
        for c in cnt:
            area = cv.contourArea(c)
            # отсеивание по площади
            if abs(area) < 300:
                continue
            ((_, _), (w, h), _) = cv.minAreaRect(c)
            (_, _), radius = cv.minEnclosingCircle(c)

            rectangle_area = w*h
            circle_area = radius ** 2 * math.pi
            aspect_ratio = w/h
            # если истина - это квадрат
            if 0.9 <= aspect_ratio <= 1.1:
                # если истина - круг
                if rectangle_area > circle_area:
                    moments = cv.moments(c)
                    try:
                        x = int(moments["m10"] / moments["m00"])
                        y = int(moments["m01"] / moments["m00"])
                    except ZeroDivisionError:
                        return False, 0, 0
                    return True, x, y
                else:
                    continue
            else:
                continue


    return False, 0 , 0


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
        if angle > 180:
            return angle - 360
        if angle < -180:
            return angle + 360
        return angle

    try:
        error = auv.get_yaw() - yaw_to_set
        error = clamp_to180(error)
        output = keep_yaw.regulator.process(error)
        output = clamp(output, -100, 100)
        output_0 = clamp(-output + speed, -100, 100)
        output_1 = clamp(output + speed, -100, 100)
        auv.set_motor_power(0, output_0)
        auv.set_motor_power(1, output_1)
    except AttributeError:
        keep_yaw.regulator = PD()
        keep_yaw.regulator.set_p_gain(0.3)
        keep_yaw.regulator.set_d_gain(0.5)


def stab_on_yellow_circle(image):
    found, x, y = find_yellow_circle(image)
    if found:
        x_center = x - (320 / 2) # ЭТО РАЗМЕР КАРТИНКИ
        y_center = y - (240 / 2)


        try:
            length = math.sqrt(x_center ** 2 + y_center ** 2)

            if length < 2.0:
                return True

            output_forward = stab_on_yellow_circle.regulator_forward.process(y_center)
            output_side = stab_on_yellow_circle.regulator_side.process(x_center)

            output_forward = clamp(output_forward, -58, 58)
            output_side = clamp(output_side)

            cnt.set_speed_forward(-output_forward)
            cnt.set_speed_side(-output_side)


        except AttributeError:
            stab_on_yellow_circle.regulator_forward = PD()
            stab_on_yellow_circle.regulator_forward.set_p_gain(0.1)
            stab_on_yellow_circle.regulator_forward.set_d_gain(0.1)

            stab_on_yellow_circle.regulator_side = PD()
            stab_on_yellow_circle.regulator_side.set_p_gain(0.1)
            stab_on_yellow_circle.regulator_side.set_d_gain(0.1)

    return False


def move_to_yellow_circle():
    image = auv.get_image_bottom()
    found, _, _ = find_yellow_circle(image)
    return found

def stab_on_circle():
    image = auv.get_image_bottom()
    stabbed = stab_on_yellow_circle()

    if stabbed:
        cnt.stop_motors()
        return True
    return False

def surface():
    cnt.set_depth(0)
    if auv.get_depth > 0.1:
        return False
    return True

cnt.set_yaw(0.0)
cnt.set_depth(0.0)
cnt.set_speed_side(0.0)
cnt.set_speed_forward(0.0)
cnt.add_mission(stab_on_circle())
cnt.add_mission(surface)

while True:
    mission = cnt.pop_mission()
    while not mission:
        cnt.update()

    if cnt.get_missions_length() is 0:
        break

