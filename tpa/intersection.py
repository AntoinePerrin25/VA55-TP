"""Distance au centre, état de passage et vitesse longitudinale des EV3."""

from math import sqrt

CROSSING_MM = (183.3, -898.4)
REQUEST_RADIUS_MM = 720.0
STORAGE_RADIUS_MM = 480.0
STOP_RADIUS_MM = 310.0
BEFORE_STORAGE_STOP_RADIUS_MM = 520.0
BEFORE_STORAGE_COMMIT_RADIUS_MM = 550.0
CONFLICT_RADIUS_MM = 220.0
CLEAR_RADIUS_MM = 320.0
FOLLOW_GAP_MM = 280.0       # Écart radial entre les centres des robots.
MIN_GAP_MM = 200.0          # Arrêt si l'écart radial descend sous cette valeur.
FRONT_STOP_MM = 150.0       # Distance mesurée par le capteur frontal.
PHASE_TIMEOUT_MS = 750


def distance_to_crossing(x_mm, y_mm):
    dx = x_mm - CROSSING_MM[0]
    dy = y_mm - CROSSING_MM[1]
    return sqrt(dx * dx + dy * dy)


def approach_side(y_mm):
    return "nord" if y_mm >= CROSSING_MM[1] else "sud"


def crossing_state(distance, passage, crossed, permitted, commit_radius=STOP_RADIUS_MM):
    if distance <= CONFLICT_RADIUS_MM:
        return "conflit", "engage", True

    if crossed:
        zone = "sortie" if distance <= STORAGE_RADIUS_MM else "ligne"
        if distance < CLEAR_RADIUS_MM and passage != "libere":
            return zone, "engage", True
        return zone, "libere", distance <= REQUEST_RADIUS_MM

    zone = "stockage" if distance <= STORAGE_RADIUS_MM else "ligne"
    if passage == "engage" or (permitted and distance <= commit_radius):
        return zone, "engage", False
    if distance <= REQUEST_RADIUS_MM:
        return zone, "approche", False
    return zone, "ligne", False


def speed_command(cruise, distance, passage, permitted, committed, leader, sensor_mm,
                  stop_radius=STOP_RADIUS_MM):
    """Toutes les vitesses sont en mm/s, tous les écarts en mm."""
    speed = cruise
    if passage == "engage" and not committed:
        return 0.0
    if passage == "approche" and not permitted:
        speed = min(speed, max(0.0, 1.5 * (distance - stop_radius)))
    if passage == "approche" and leader is not None:
        gap = leader["gap_mm"]
        follow = max(0.0, leader["speed_mm_s"] + (gap - FOLLOW_GAP_MM))
        speed = min(speed, follow if gap > MIN_GAP_MM else 0.0)
    if sensor_mm is not None:
        speed = min(speed, max(0.0, sensor_mm - FRONT_STOP_MM))
    return speed


if __name__ == "__main__":
    assert crossing_state(450, "ligne", False, False) == ("stockage", "approche", False)
    assert crossing_state(310, "approche", False, False) == ("stockage", "approche", False)
    assert crossing_state(310, "approche", False, True) == ("stockage", "engage", False)
    assert crossing_state(210, "engage", False, False) == ("conflit", "engage", True)
    assert crossing_state(300, "engage", True, False) == ("sortie", "engage", True)
    assert crossing_state(330, "engage", True, False) == ("sortie", "libere", True)
    assert crossing_state(730, "libere", True, False) == ("ligne", "libere", False)

    assert speed_command(100, 310, "approche", False, False, None, None) == 0
    assert speed_command(100, 450, "approche", False, False, None, None) == 100
    assert speed_command(100, 210, "engage", False, False, None, None) == 0
    assert speed_command(100, 210, "engage", False, True, None, None) == 100
    leader = {"gap_mm": 280, "speed_mm_s": 45}
    assert speed_command(100, 650, "approche", False, False, leader, None) == 45
    assert speed_command(100, 650, "approche", False, False, leader, 150) == 0
    assert crossing_state(530, "approche", False, True, BEFORE_STORAGE_COMMIT_RADIUS_MM)[1] == "engage"
    assert speed_command(100, 520, "approche", False, False, None, None, BEFORE_STORAGE_STOP_RADIUS_MM) == 0
    print("Règles de passage EV3 : OK")
