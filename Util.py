import math

def heuristic(coord1, coord2):
    """Euclidean distance as heuristic."""
    return math.sqrt((coord1[0] - coord2[0])**2 + (coord1[1] - coord2[1])**2)

def calculate_time(distance, speed):
    """Calculates travel time based on speed."""
    return distance / speed
