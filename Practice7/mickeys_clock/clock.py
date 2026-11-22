
import math
from datetime import datetime


def get_current_time():
    """
    Get the current system time.
    Returns hour, minute and second.
    """
    now = datetime.now()

    hour = now.hour
    minute = now.minute
    second = now.second

    return hour, minute, second


def calculate_angles(minute, second):
    """
    Calculate rotation angles for clock hands.
    """

    minutes_angle = minute * 6 + second * 0.1
    seconds_angle = second * 6

    return minutes_angle, seconds_angle


def rotate_point(x, y, angle):
    """
    Rotate a point around the origin.
    """

    radians = math.radians(angle)

    new_x = x * math.cos(radians) - y * math.sin(radians)
    new_y = x * math.sin(radians) + y * math.cos(radians)

    return new_x, new_y
