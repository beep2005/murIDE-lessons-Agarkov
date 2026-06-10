import cv2 as cv
import pymurapi as mur
import math

auv = mur.mur_init()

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


def binary_image():
    image = auv.get_image_bottom()

    imageHSV = cv.cvtColor(image, cv.COLOR_BGR2HSV)

    low_hsv_blue = (98, 180,146)#(99, 150, 150)
    max_hsv_blue = (120,255,255)#(100, 255, 255)

    blue_hsv_mask = cv.inRange(imageHSV, low_hsv_blue, max_hsv_blue)

    low_hsv_yellow = (30, 150, 100)
    max_hsv_yellow = (38, 255, 255)

    yellow_hsv_mask = cv.inRange(imageHSV, low_hsv_yellow, max_hsv_yellow)

    low_hsv_green = (50, 150, 50)
    max_hsv_green = (75, 255, 255)

    green_hsv_mask = cv.inRange(imageHSV, low_hsv_green, max_hsv_green)

    result_mask = green_hsv_mask + blue_hsv_mask + yellow_hsv_mask

    cv.imshow("all", result_mask)
    cv.waitKey()


while True:
    image = auv.get_image_bottom()
    found, x, y = find_yellow_circle(image)

    if found:
        cv.circle(image, (x ,y), 4, (255, 0, 255), 4)
        cv.imshow('window', image)
        cv.waitKey(5)
