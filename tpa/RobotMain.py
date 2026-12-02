#!/usr/bin/env pybricks-micropython

from os import listdir

from RobotState import RobotState
from RobotLineFollower import RobotLineFollower

MODE_BANG_BANG = "bang_bang"
MODE_PID = "pid"
EXPERIENCE_TAPIS = "tapis"
EXPERIENCE_LIGNE_1M = "ligne_1m"
LOCALIZATION_ODOMETRY = "odometry"
LOCALIZATION_GYRO = "gyro"
LOCALIZATION_KALMAN = "kalman"


MODE = MODE_PID # [CB]: MODE_PID|MODE_BANG_BANG
EXPERIENCE = EXPERIENCE_TAPIS # [CB]: EXPERIENCE_TAPIS|EXPERIENCE_LIGNE_1M
PID_LOG = "suivi_pid_{0}.csv".format(EXPERIENCE)
LOCALIZATION_MODE = LOCALIZATION_KALMAN # [CB]: LOCALIZATION_ODOMETRY|LOCALIZATION_GYRO|LOCALIZATION_KALMAN
TARGET_DISTANCE_MM = 1000 if EXPERIENCE == EXPERIENCE_LIGNE_1M else None
WHEEL_DIAMETER_MM = 56.0
AXLE_TRACK_MM = 114.0
KALMAN_Q = 25.0  # incertitude du taux de rotation odometrique, deg^2/s
KALMAN_R = 4.0   # incertitude de l'angle gyro, deg^2

MQTT_BROKER = "10.90.156.223"
MQTT_PORT = 1883
ROBOT_ID = None  # None : ID automatique. Une lettre unique reste possible.
START_POSE = (183.4, 32.7, 180.0)  # Haut du huit, vers la gauche sur la carte.
INVERT_POSE_Y = True
HEADING_SIGN = -1  # Le cap doit augmenter dans un virage à gauche.

def automatic_robot_id():
    net = "/sys/class/net"
    interfaces = sorted(listdir(net))
    for prefixes in (("wl",), ("eth", "en")):
        for interface in interfaces:
            if any(interface.startswith(prefix) for prefix in prefixes):
                with open(net + "/" + interface + "/address") as address_file:
                    mac = address_file.read().strip().replace(":", "").upper()
                if len(mac) == 12 and mac != "000000000000":
                    return "EV3-" + mac
    raise ValueError("Aucune adresse MAC Wi-Fi ou Ethernet EV3")


if __name__ == "__main__":
    robot_id = ROBOT_ID
    if EXPERIENCE == EXPERIENCE_TAPIS:
        if robot_id is None:
            robot_id = automatic_robot_id()
        if (not isinstance(robot_id, str) or not 1 <= len(robot_id) <= 16
                or any(c not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in robot_id)):
            raise ValueError("ROBOT_ID invalide")
        print("Robot MQTT : " + robot_id)

    robot = RobotState(
        wheel_diameter=WHEEL_DIAMETER_MM, axle_track=AXLE_TRACK_MM,
        q=KALMAN_Q, r=KALMAN_R, filename="trajectoire.csv", heading_sign=HEADING_SIGN)
    follower = RobotLineFollower(robot)
    if EXPERIENCE == EXPERIENCE_TAPIS:
        from RobotIntersection import RobotIntersection
        follower.set_intersection(
            RobotIntersection(robot, robot_id, MQTT_BROKER, MQTT_PORT, START_POSE, INVERT_POSE_Y))
    if MODE == MODE_BANG_BANG:
        follower.run_bang_bang("bang_bang.csv")
    else:
        follower.run_pid(PID_LOG, TARGET_DISTANCE_MM, LOCALIZATION_MODE)
