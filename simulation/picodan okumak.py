import serial
port = serial.Serial("COM15", 115200)   # kendi numaran
while True:
    print(port.readline().decode().strip())