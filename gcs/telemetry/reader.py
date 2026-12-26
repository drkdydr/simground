from pymavlink import mavutil
from dataclasses import replace
from gcs.core.models import TelemetryData
baglanti=mavutil.mavlink_connection("udpin:127.0.0.1:14550")
baglanti.wait_heartbeat()
print("Drone baglandi")
veri=TelemetryData(connected=True)
while True:
    mesaj=baglanti.recv_match(type=["VFR_HUD","GLOBAL_POSITION_INT"],blocking=True)
    if mesaj.get_type()=="VFR_HUD":
        veri=replace(veri,altitude_m=mesaj.alt,ground_speed_mps=mesaj.groundspeed)
    else:
        veri=replace(veri,latitude=mesaj.lat/1e7,longitude=mesaj.lon/1e7)
    print(veri)
