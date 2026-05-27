from robot_hardware import ArduinoRobotController
import time

robot = ArduinoRobotController(port="COM3", baudrate=9600)

robot.move_forward()
time.sleep(1)

robot.turn_left()
time.sleep(1)

robot.turn_right()
time.sleep(1)

robot.stop()
robot.close()