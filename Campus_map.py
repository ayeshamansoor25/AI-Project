import csv
import networkx as nx

def dms_to_decimal(degrees, minutes, seconds, direction):
    decimal = float(degrees) + float(minutes)/60 + float(seconds)/3600
    if direction.upper() in ['S', 'W']:
        decimal *= -1
    return decimal

def load_graph(edge_file, coord_file):
    G = nx.Graph()

    # Load edge data
    with open(edge_file, 'r', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            node1 = row["Place 1"].strip()
            node2 = row["Place 2"].strip()
            distance = float(row["Distance"])
            G.add_edge(node1, node2, weight=distance)

    # Load coordinate data
    coords = {}
    with open(coord_file, 'r', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row["Place"].strip()
            lat = dms_to_decimal(row["Lat_Deg"], row["Lat_Min"], row["Lat_Sec"], row["Lat_Dir"])
            lon = dms_to_decimal(row["Lon_Deg"], row["Lon_Min"], row["Lon_Sec"], row["Lon_Dir"])
            coords[name] = (lat, lon)

    return G, coords
