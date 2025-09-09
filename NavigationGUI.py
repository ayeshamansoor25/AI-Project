import tkinter as tk
from tkinter import ttk, messagebox
from Campus_map import load_graph
from PathFinding import a_star, dfs_all_paths
from Util import heuristic, calculate_time
try:
    from tkintermapview import TkinterMapView
    MAP_AVAILABLE = True
except ImportError:
    MAP_AVAILABLE = False
    print("tkintermapview not available. Map functionality will be disabled.")

# Load graph and coordinates
try:
    G, coords = load_graph("campus.csv", "campus_coords.csv")
    adj_dict = {
        node: [(neighbor, data["weight"]) for neighbor, data in G[node].items()]
        for node in G.nodes
    }
    
    # Debug: Print available locations
    print("Available locations in graph:", sorted(list(adj_dict.keys())))
    print("Available locations in coords:", sorted(list(coords.keys())))
    
    # Check for mismatches
    graph_locations = set(adj_dict.keys())
    coord_locations = set(coords.keys())
    
    missing_coords = graph_locations - coord_locations
    missing_graph = coord_locations - graph_locations
    
    if missing_coords:
        print(f"WARNING: Locations in graph but missing coordinates: {missing_coords}")
    if missing_graph:
        print(f"WARNING: Locations with coordinates but missing from graph: {missing_graph}")

except Exception as e:
    print(f"Error loading data: {e}")
    adj_dict = {}
    coords = {}

# --- GUI Setup ---
app = tk.Tk()
app.title("Campus Navigation System")
app.geometry("1000x600" if MAP_AVAILABLE else "500x600")

# --- Input Section ---
control_frame = tk.Frame(app)
control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

tk.Label(control_frame, text="Start Location").pack()
start_var = tk.StringVar()
start_dropdown = ttk.Combobox(control_frame, textvariable=start_var, width=37)
start_dropdown['values'] = sorted(list(adj_dict.keys()))
start_dropdown.pack()

tk.Label(control_frame, text="Destination").pack()
goal_var = tk.StringVar()
goal_dropdown = ttk.Combobox(control_frame, textvariable=goal_var, width=37)
goal_dropdown['values'] = sorted(list(adj_dict.keys()))
goal_dropdown.pack()

tk.Label(control_frame, text="Avoid Locations (comma-separated)").pack()
avoid_entry = tk.Entry(control_frame, width=40)
avoid_entry.pack()

tk.Label(control_frame, text="Travel Mode").pack()
mode_var = tk.StringVar()
mode_dropdown = ttk.Combobox(control_frame, textvariable=mode_var)
mode_dropdown['values'] = ["Walk", "Bike", "Car"]
mode_dropdown.current(0)
mode_dropdown.pack()

# --- Buttons Section (Place buttons BEFORE output to ensure visibility) ---
button_frame = tk.Frame(control_frame)
button_frame.pack(pady=10)

tk.Button(button_frame, text="Show Shortest Path", command=lambda: show_shortest_path(), bg='lightblue', font=('Arial', 10, 'bold')).pack(pady=3, fill='x')
tk.Button(button_frame, text="Show All Paths", command=lambda: show_all_paths(), bg='lightgreen', font=('Arial', 10, 'bold')).pack(pady=3, fill='x')
tk.Button(button_frame, text="Clear Results", command=lambda: clear_results(), bg='lightcoral', font=('Arial', 10, 'bold')).pack(pady=3, fill='x')

# Text widget for simple output (shortest path)
output_text = tk.Text(control_frame, wrap=tk.WORD, height=6, width=50)
output_text.pack(pady=5)

# Create a frame for scrollable path results
output_frame = tk.Frame(control_frame)
output_frame.pack(pady=5, fill=tk.BOTH, expand=True)

# Create scrollable frame for path results with both vertical and horizontal scrolling
canvas = tk.Canvas(output_frame, height=200)  # Reduced height
v_scrollbar = ttk.Scrollbar(output_frame, orient="vertical", command=canvas.yview)
h_scrollbar = ttk.Scrollbar(output_frame, orient="horizontal", command=canvas.xview)

scrollable_frame = ttk.Frame(canvas)

def configure_scroll_region(event):
    canvas.configure(scrollregion=canvas.bbox("all"))

scrollable_frame.bind("<Configure>", configure_scroll_region)

canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

# Pack scrollbars and canvas
canvas.grid(row=0, column=0, sticky="nsew")
v_scrollbar.grid(row=0, column=1, sticky="ns")
h_scrollbar.grid(row=1, column=0, sticky="ew")

# Configure grid weights for proper resizing
output_frame.grid_rowconfigure(0, weight=1)
output_frame.grid_columnconfigure(0, weight=1)

# Store current paths for reference
current_paths = []

# --- Map View (if available) ---
map_widget = None
path_markers = []

if MAP_AVAILABLE and coords:
    map_widget = TkinterMapView(app, width=600, height=580, corner_radius=0)
    map_widget.pack(side=tk.RIGHT, padx=10, pady=10)
    map_widget.set_zoom(18)
    
    # Center map based on average location
    avg_lat = sum(lat for lat, lon in coords.values()) / len(coords)
    avg_lon = sum(lon for lat, lon in coords.values()) / len(coords)
    map_widget.set_position(avg_lat, avg_lon)
    
    # Place markers for all known places (smaller markers)
    for name, (lat, lon) in coords.items():
        map_widget.set_marker(lat, lon, text=name, marker_color_circle="blue", marker_color_outside="darkblue", text_color="black", font=("Arial", 8))

def clear_map_paths():
    """Clear all path markers from the map."""
    global path_markers
    if map_widget:
        for item in path_markers:
            try:
                item.delete()
            except:
                pass
        path_markers = []

def clear_path_results():
    """Clear all path result widgets."""
    for widget in scrollable_frame.winfo_children():
        widget.destroy()
    global current_paths
    current_paths = []

def show_individual_path(path_index):
    """Show a specific path on the map."""
    if 0 <= path_index < len(current_paths):
        path_info = current_paths[path_index]
        path = path_info['path']
        color = path_info['color']
        plot_on_map(path, color=color)

def create_path_widget(path, distance, time, path_index, color):
    """Create a widget for displaying a single path with a show button."""
    # Create frame for this path
    path_frame = tk.Frame(scrollable_frame, relief=tk.RIDGE, bd=1, bg='white')
    path_frame.pack(fill=tk.X, padx=5, pady=2)
    
    # Top row: Path number and button
    top_row = tk.Frame(path_frame, bg='white')
    top_row.pack(fill=tk.X, padx=5, pady=3)
    
    # Path number label
    path_num_label = tk.Label(top_row, text=f"Path {path_index + 1}", 
                             font=('Arial', 10, 'bold'), bg='white', fg=color)
    path_num_label.pack(side=tk.LEFT)
    
    # Show path button (fixed width)
    show_btn = tk.Button(top_row, text="Show Path", 
                        command=lambda: show_individual_path(path_index),
                        bg=color, fg='white', font=('Arial', 8, 'bold'),
                        relief=tk.RAISED, bd=2, width=10)
    show_btn.pack(side=tk.RIGHT, padx=5)
    
    # Path route (wrapped text)
    path_text = ' → '.join(path)
    # If path is too long, wrap it
    if len(path_text) > 50:  # Adjust this threshold as needed
        # Break long paths into multiple lines
        words = path_text.split(' → ')
        wrapped_lines = []
        current_line = []
        current_length = 0
        
        for word in words:
            if current_length + len(word) + 3 <= 50:  # +3 for ' → '
                current_line.append(word)
                current_length += len(word) + 3
            else:
                if current_line:
                    wrapped_lines.append(' → '.join(current_line))
                current_line = [word]
                current_length = len(word)
        
        if current_line:
            wrapped_lines.append(' → '.join(current_line))
        
        path_text = '\n'.join(wrapped_lines)
    
    path_label = tk.Label(path_frame, text=path_text, 
                         font=('Arial', 8), bg='white', fg='black', 
                         anchor='w', justify='left', wraplength=380)
    path_label.pack(anchor='w', padx=5, fill='x')
    
    # Distance and time
    details_label = tk.Label(path_frame, text=f"Distance: {distance:.2f}m  •  Time: {time:.2f} min", 
                           font=('Arial', 8), bg='white', fg='gray', anchor='w')
    details_label.pack(anchor='w', padx=5, pady=(0, 3))
    
    return path_frame

def plot_on_map(path, color="red"):
    """Plot a single path on the map."""
    if not map_widget:
        return
        
    clear_map_paths()
    points = []
    for node in path:
        if node in coords:
            lat, lon = coords[node]
            points.append((lat, lon))
            try:
                # Create smaller, colored markers for path nodes
                marker = map_widget.set_marker(lat, lon, text=node, 
                                             marker_color_circle=color, 
                                             marker_color_outside="darkred" if color == "red" else "navy",
                                             text_color="black", 
                                             font=("Arial", 9, "bold")
                                            )
                path_markers.append(marker)
            except:
                pass

    if len(points) >= 2:
        try:
            polyline = map_widget.set_path(points, color=color, width=4)
            path_markers.append(polyline)
        except:
            pass

# --- Logic Functions ---
def validate_inputs():
    start = start_var.get().strip()
    goal = goal_var.get().strip()
    
    if not start or not goal:
        messagebox.showerror("Invalid Input", "Please select both start and destination.")
        return None, None
        
    if start not in adj_dict:
        messagebox.showerror("Invalid Input", f"Start location '{start}' not found in map.")
        return None, None
        
    if goal not in adj_dict:
        messagebox.showerror("Invalid Input", f"Destination '{goal}' not found in map.")
        return None, None
        
    if start == goal:
        messagebox.showinfo("Same Location", "Start and destination are the same!")
        return None, None
        
    return start, goal

def show_shortest_path():
    output_text.delete("1.0", tk.END)
    clear_path_results()  # Clear path results when showing shortest path

    start, goal = validate_inputs()
    if not start or not goal:
        clear_map_paths()
        return

    mode = mode_var.get()
    speed = {"Walk": 5, "Bike": 20, "Car": 40}.get(mode, 5)

    avoid_input = avoid_entry.get().strip()
    avoid = []
    if avoid_input:
        avoid = [a.strip() for a in avoid_input.split(",") if a.strip()]
        # Validate avoid locations
        invalid_avoid = [loc for loc in avoid if loc not in adj_dict]
        if invalid_avoid:
            messagebox.showwarning("Invalid Avoid Locations", 
                                 f"These locations are not valid: {', '.join(invalid_avoid)}")
            avoid = [loc for loc in avoid if loc in adj_dict]

    try:
        path, distance = a_star(adj_dict, start, goal, heuristic, coords, avoid_nodes=avoid)

        if path and distance != float('inf'):
            time = calculate_time(distance / 1000, speed)  # Convert meters to km
            output_text.insert(tk.END, f"Shortest Path ({mode}):\n{' -> '.join(path)}\n\n")
            output_text.insert(tk.END, f"Distance: {distance:.2f} meters\n")
            output_text.insert(tk.END, f"Estimated Time: {time:.2f} minutes\n")
            if avoid:
                output_text.insert(tk.END, f"Avoided locations: {', '.join(avoid)}\n")
            plot_on_map(path, color="red")  # Red color for shortest path
        else:
            output_text.insert(tk.END, "No path found between the selected locations.\n")
            if avoid:
                output_text.insert(tk.END, "Try removing some avoided locations.\n")
            clear_map_paths()
            
    except Exception as e:
        output_text.insert(tk.END, f"Error finding path: {str(e)}\n")
        clear_map_paths()

def show_all_paths():
    output_text.delete("1.0", tk.END)
    clear_path_results()  # Clear previous path widgets

    start, goal = validate_inputs()
    if not start or not goal:
        clear_map_paths()
        return

    avoid_input = avoid_entry.get().strip()
    avoid = []
    if avoid_input:
        avoid = [a.strip() for a in avoid_input.split(",") if a.strip()]
        avoid = [loc for loc in avoid if loc in adj_dict]

    try:
        all_paths = dfs_all_paths(adj_dict, start, goal, max_paths=10, max_depth=20, avoid_nodes=avoid)
        
        if not all_paths:
            output_text.insert(tk.END, "No paths found between the selected locations.\n")
            if avoid:
                output_text.insert(tk.END, "Try removing some avoided locations.\n")
            clear_map_paths()
            return

        mode = mode_var.get()
        speed = {"Walk": 5, "Bike": 20, "Car": 40}.get(mode, 5)

        output_text.insert(tk.END, f"Found {len(all_paths)} path(s) from {start} to {goal}:\n")
        output_text.insert(tk.END, "Click 'Show Path' button to view individual paths on map.\n\n")

        # Define colors for different paths
        path_colors = ["red", "blue", "green", "orange", "purple", "brown", "pink", "gray", "olive", "cyan"]
        
        # Clear and populate current_paths
        global current_paths
        current_paths = []

        for i, path in enumerate(all_paths):
            total_distance = 0
            for u, v in zip(path, path[1:]):
                for neighbor, weight in adj_dict[u]:
                    if neighbor == v:
                        total_distance += weight
                        break
            travel_time = calculate_time(total_distance / 1000, speed)  # Convert to km
            color = path_colors[i % len(path_colors)]
            
            # Store path info
            current_paths.append({
                'path': path,
                'distance': total_distance,
                'time': travel_time,
                'color': color
            })
            
            # Create widget for this path
            create_path_widget(path, total_distance, travel_time, i, color)

        # Clear map initially - user will select which path to show
        clear_map_paths()
            
    except Exception as e:
        output_text.insert(tk.END, f"Error finding paths: {str(e)}\n")
        clear_map_paths()

# Add a button to clear results
def clear_results():
    output_text.delete("1.0", tk.END)
    clear_path_results()
    clear_map_paths()

# Add status label
status_label = tk.Label(control_frame, text=f"Loaded {len(adj_dict)} locations", fg='green')
status_label.pack(pady=5)

if not MAP_AVAILABLE:
    tk.Label(control_frame, text="Map view unavailable\n(install tkintermapview)", fg='orange').pack()

app.mainloop()