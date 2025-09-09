# from Campus_map import load_graph
# from PathFinding import dfs_all_paths

# G, coords = load_graph("campus.csv", "campus_coords.csv")

# adj_dict = {
#     node: [(neighbor, data["weight"]) for neighbor, data in G[node].items()]
#     for node in G.nodes
# }

# path, distance = a_star(graph, start, goal, heuristic)

# print("DFS Path:", path)
# print("Distance:", dist)

from Campus_map import load_graph
from PathFinding import dfs_all_paths
from PathFinding import a_star
from Util import heuristic
from Util import calculate_time

G, coords = load_graph("campus.csv", "campus_coords.csv")

adj_dict = {
    node: [(neighbor, data["weight"]) for neighbor, data in G[node].items()]
    for node in G.nodes
}

start = "Cafe"
goal = "CS Department"

avoid = ["Faculty Offices", "Security Office"]

# speeds in km/h
mode = "Walk"
if mode == "Walk":
    speed = 5
elif mode == "Bike":
    speed = 20
elif mode == "Car":
    speed = 40
else:
    speed = 5  # default fallback

path, distance = a_star(adj_dict, start, goal, heuristic, coords)

# convert distance (meters) to km
time = calculate_time(distance / 1000, speed)

print(f"Mode: {mode}")
print(f"Shortest Path: {' -> '.join(path)}")
print(f"Distance: {distance} m")
print(f"Time: {time:.2f} minutes")
