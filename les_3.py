import pymurapi as mur
import cv2 as cv

auv = mur.mur_init()

while True:
    #вывод глубины
    depth = auv.get_depth()
    print(depth)
    
    #вывод курса
    yaw = auv.get_yaw()
    print(yaw)
    
    #получение изображения
    image = auv.get_image_front()
    cv.imshow("", image)
    cv.waitKey(10)
    
    # 0 - номер мотора
    #тяга от -100 до 100
    auv.set_motor_power(0, 50)
    
    auv.drop()
    
    auv.shoot()
    
