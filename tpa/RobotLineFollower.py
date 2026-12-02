from pybricks.parameters import Button
from pybricks.tools import StopWatch, wait


class RobotLineFollower:
    def __init__(
        self,
        robot,
        speed=200,
        setpoint=None,
        period_ms=10,
        kp=0.65,
        ki=0.0,
        kd=0.0175,
        max_steering=300,
        integral_limit=100,
        derivative_filter=0.15,
    ):
        self.robot = robot
        self.speed = speed
        self.setpoint = robot.sensor.reflection_threshold if setpoint is None else setpoint
        self.period_ms = period_ms
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.max_steering = max_steering
        self.integral_limit = integral_limit
        self.derivative_filter = derivative_filter
        self.intersection = None

    def set_intersection(self, intersection):
        self.intersection = intersection

    def _command(self, speed, steering):
        if self.intersection is not None:
            speed = self.intersection.limit(speed)
            if self.intersection.holding:
                steering = 0
        if speed == 0:
            self.robot.drive.stop()
        else:
            self.robot.drive.drive(speed, steering)
        return speed

    def _limit(self, value, minimum, maximum):
        return max(minimum, min(value, maximum))

    def _open_log(self, filename, mode):
        log = open(filename, "w")
        log.write("time_ms,reflection,error,integral,derivative,steering,mode\n")
        return log

    def run_bang_bang(self, filename="bang_bang.csv"):
        log = self._open_log(filename, "bang_bang")
        watch = StopWatch()

        try:
            while True:
                current_time = watch.time()
                pressed = self.robot.ev3.buttons.pressed()
                if Button.CENTER in pressed:
                    break
                reflection = self.robot.sensor.getReflection()
                error = reflection - self.setpoint
                steering = -self.max_steering if error < 0 else self.max_steering
                self._command(self.speed, steering)
                self.robot.note_command()
                self.robot.update_localization("odometry", reflection=reflection)
                log.write("{0},{1},{2},0,0,{3},bang_bang\n".format(
                    watch.time(), reflection, error, steering
                ))
                wait(max(0, self.period_ms - (watch.time() - current_time)))
        finally:
            self.robot.drive.stop()
            if self.intersection is not None:
                self.intersection.close()
            self.robot.close()
            log.close()

    def run_pid(
        self,
        filename="suivi_pid.csv",
        target_distance_mm=None,
        localization_mode="kalman",
    ):
        log = self._open_log(filename, "pid")
        watch = StopWatch()
        integral = 0
        previous_error = None
        previous_time = watch.time()
        filtered_derivative = 0
        if target_distance_mm is not None:
            self.robot.drive.reset_distance()
        self.robot.reset_localization()
        self.robot.update_localization(localization_mode, force=True, reflection=0)

        try:
            while True:
                current_time = watch.time()
                pressed = self.robot.ev3.buttons.pressed()
                if Button.CENTER in pressed:
                    break
                if (
                    target_distance_mm is not None
                    and self.robot.drive.distance_mm() >= target_distance_mm
                ):
                    break
                reflection = self.robot.sensor.getReflection()
                error = reflection - self.setpoint
                dt = max(current_time - previous_time, 1) / 1000.0
                raw_derivative = 0.0 if previous_error is None else (error - previous_error) / dt
                filtered_derivative = (
                    self.derivative_filter * raw_derivative
                    + (1 - self.derivative_filter) * filtered_derivative
                )
                derivative = filtered_derivative
                previous_error = error
                previous_time = current_time
                integral_candidate = integral + error * dt
                integral_candidate = self._limit(
                    integral_candidate, -self.integral_limit, self.integral_limit
                )
                proportional_derivative = self.kp * error + self.kd * derivative
                candidate_steering = (
                    proportional_derivative + self.ki * integral_candidate
                )
                next_integral = integral
                if not (
                    abs(candidate_steering) > self.max_steering
                    and candidate_steering * error > 0
                ):
                    next_integral = integral_candidate
                steering = proportional_derivative + self.ki * next_integral
                steering = self._limit(steering, -self.max_steering, self.max_steering)
                if self._command(self.speed, steering) != 0:
                    integral = next_integral
                self.robot.note_command()
                self.robot.update_localization(localization_mode, reflection=reflection)
                log.write("{0},{1},{2},{3},{4},{5},pid\n".format(
                    watch.time(), reflection, error, integral, derivative, steering
                ))
                wait(max(0, self.period_ms - (watch.time() - current_time)))
        finally:
            self.robot.drive.stop()
            if self.intersection is not None:
                self.intersection.close()
            self.robot.close()
            log.close()
