import pymurapi as mur
import time

auv = mur.mur_init()

while True:
    yaw = auv.get_yaw()
    time.sleep(0.1)
    print(yaw)