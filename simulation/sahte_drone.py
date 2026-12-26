import platform
platform.system = lambda: "Linux"
import time
from pymavlink import mavutil
drone=mavutil.mavlink_connection("udpout:127.0.0.1:14550")
irtifa=50
enlem=399300000
while True:
    drone.mav.heartbeat_send(mavutil.mavlink.MAV_TYPE_QUADROTOR, mavutil.mavlink.MAV_AUTOPILOT_PX4, 0, 0, 0)
    drone.mav.vfr_hud_send(10,20,30,40,irtifa,60)
    drone.mav.global_position_int_send(0,enlem,328500000,0,0,0,0,0,0)
    irtifa=irtifa+1
    enlem=enlem+1000
    time.sleep(1)
