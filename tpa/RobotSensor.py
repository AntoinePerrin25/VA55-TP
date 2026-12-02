from pybricks.ev3devices import ColorSensor, GyroSensor
from pybricks.parameters import Port


# Références mesurées sur le tapis (tpb/test_tapis_course.py).
BLACK_REFLECTION = 9.3
WHITE_REFLECTION = 68


class RobotSensor:
    def __init__(self, port=Port.S1, gyro_port=Port.S3):
        self.sensor = ColorSensor(port)
        self.reflection_threshold = (BLACK_REFLECTION + WHITE_REFLECTION) / 2
        self.reflection = None
        self.orange_active = False
        self.orange_count = 0
        self._orange_samples = 0
        self.gyro = None
        if gyro_port is not None:
            try:
                self.gyro = GyroSensor(gyro_port)
            except OSError:
                self.gyro = None

    def getReflection(self):
        reflection = self.sensor.reflection()
        self.reflection = reflection
        if self.orange_active:
            changed = reflection < 57 or reflection > 65
        else:
            changed = 59 <= reflection <= 63
        self._orange_samples = self._orange_samples + 1 if changed else 0
        if self._orange_samples >= 3:
            self.orange_active = not self.orange_active
            if self.orange_active:
                self.orange_count += 1
            self._orange_samples = 0
        return reflection

    def surface(self, reflection):
        if self.orange_active:
            return "repere"
        return "noir" if reflection < self.reflection_threshold else "blanc"

    def gyro_angle(self):
        # Le gyro brut augmente dans l'autre sens que les moteurs.
        return None if self.gyro is None else -self.gyro.angle()

    def reset_gyro(self):
        if self.gyro is not None:
            self.gyro.reset_angle(0)
