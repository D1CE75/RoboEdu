import serial
import time


class SimRobotController:
    def move_forward(self):
        print("SIM: forward")

    def move_backward(self):
        print("SIM: backward")

    def turn_left(self):
        print("SIM: left")

    def turn_right(self):
        print("SIM: right")

    def stop(self):
        print("SIM: stop")


class ArduinoRobotController:
    def __init__(self, port="COM3", baudrate=9600):
        self.port = port
        self.baudrate = baudrate
        self.ser = None

    def connect(self):
        if self.ser is None or not self.ser.is_open:
            self.ser = serial.Serial(self.port, self.baudrate, timeout=1)
            time.sleep(2)

    def send(self, command: str):
        self.connect()
        self.ser.write((command + "\n").encode("utf-8"))

    def move_forward(self):
        self.send("F")

    def move_backward(self):
        self.send("B")

    def turn_left(self):
        self.send("L")

    def turn_right(self):
        self.send("R")

    def stop(self):
        self.send("S")

    def close(self):
        if self.ser and self.ser.is_open:
            self.ser.close()