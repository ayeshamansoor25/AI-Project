import heapq

def a_star(graph, start, goal, heuristic, coords=None, avoid_nodes=None):
    """
    A* pathfinding algorithm with error handling and coordinate validation.
    """
    if avoid_nodes is None:
        avoid_nodes = set()
    else:
        avoid_nodes = set(avoid_nodes)

    # Validate inputs
    if start not in graph:
        raise ValueError(f"Start node '{start}' not found in graph")
    if goal not in graph:
        raise ValueError(f"Goal node '{goal}' not found in graph")
    
    # Check if start or goal are in avoid_nodes
    if start in avoid_nodes:
        raise ValueError(f"Start node '{start}' is in avoid list")
    if goal in avoid_nodes:
        raise ValueError(f"Goal node '{goal}' is in avoid list")

    queue = [(0, start)]
    costs = {start: 0}
    paths = {start: None}
    visited = set()

    while queue:
        current_f_cost, current = heapq.heappop(queue)
        
        # Skip if already processed
        if current in visited:
            continue
            
        visited.add(current)

        # Check if we reached the goal
        if current == goal:
            path = []
            node = current
            while node is not None:
                path.append(node)
                node = paths[node]
            return path[::-1], costs[goal]

        # Skip if current node should be avoided (except start)
        if current in avoid_nodes and current != start:
            continue

        # Explore neighbors
        for neighbor, distance in graph.get(current, []):
            # Skip avoided nodes (except goal)
            if neighbor in avoid_nodes and neighbor != goal:
                continue
                
            # Skip if already visited
            if neighbor in visited:
                continue

            new_cost = costs[current] + distance
            
            # If we found a better path to this neighbor
            if neighbor not in costs or new_cost < costs[neighbor]:
                costs[neighbor] = new_cost
                
                # Calculate heuristic if coordinates are available
                h_cost = 0
                if coords and neighbor in coords and goal in coords:
                    try:
                        h_cost = heuristic(coords[neighbor], coords[goal])
                    except KeyError as e:
                        print(f"Warning: Coordinates not found for {e}. Using 0 heuristic.")
                        h_cost = 0
                
                priority = new_cost + h_cost
                heapq.heappush(queue, (priority, neighbor))
                paths[neighbor] = current

    # No path found
    return None, float('inf')


def dfs_all_paths(graph, start, goal, max_depth=12, max_paths=10, avoid_nodes=None):
    """
    Find all paths using DFS with depth and count limits.
    """
    if avoid_nodes is None:
        avoid_nodes = set()
    else:
        avoid_nodes = set(avoid_nodes)

    # Validate inputs
    if start not in graph:
        raise ValueError(f"Start node '{start}' not found in graph")
    if goal not in graph:
        raise ValueError(f"Goal node '{goal}' not found in graph")
    
    if start in avoid_nodes:
        raise ValueError(f"Start node '{start}' is in avoid list")
    if goal in avoid_nodes:
        raise ValueError(f"Goal node '{goal}' is in avoid list")

    all_paths = []

    def dfs(current, path, visited, depth):
        # Stop if we've reached limits
        if depth > max_depth or len(all_paths) >= max_paths:
            return
            
        # Found the goal
        if current == goal:
            all_paths.append(path[:])  # Make a copy of the path
            return

        # Skip avoided nodes (except start and goal)
        if current in avoid_nodes and current != start and current != goal:
            return

        # Explore neighbors
        for neighbor, _ in graph.get(current, []):
            if neighbor not in visited:
                # Skip avoided nodes (except goal)
                if neighbor in avoid_nodes and neighbor != goal:
                    continue
                    
                # Continue DFS
                new_visited = visited | {neighbor}
                dfs(neighbor, path + [neighbor], new_visited, depth + 1)

    # Start DFS
    dfs(start, [start], {start}, 0)
    
    # Sort paths by length (shorter paths first)
    all_paths.sort(key=len)
    
    return all_paths


def dijkstra(graph, start, goal, avoid_nodes=None):
    """
    Dijkstra's algorithm for finding shortest path (alternative to A*).
    """
    if avoid_nodes is None:
        avoid_nodes = set()
    else:
        avoid_nodes = set(avoid_nodes)

    # Validate inputs
    if start not in graph:
        raise ValueError(f"Start node '{start}' not found in graph")
    if goal not in graph:
        raise ValueError(f"Goal node '{goal}' not found in graph")

    queue = [(0, start)]
    distances = {start: 0}
    previous = {start: None}
    visited = set()

    while queue:
        current_dist, current = heapq.heappop(queue)
        
        if current in visited:
            continue
            
        visited.add(current)

        if current == goal:
            # Reconstruct path
            path = []
            node = current
            while node is not None:
                path.append(node)
                node = previous[node]
            return path[::-1], distances[goal]

        # Skip avoided nodes (except start)
        if current in avoid_nodes and current != start:
            continue

        for neighbor, weight in graph.get(current, []):
            if neighbor in visited:
                continue
                
            # Skip avoided nodes (except goal)
            if neighbor in avoid_nodes and neighbor != goal:
                continue

            new_distance = distances[current] + weight

            if neighbor not in distances or new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                previous[neighbor] = current
                heapq.heappush(queue, (new_distance, neighbor))

    return None, float('inf')


def bfs_shortest_path(graph, start, goal, avoid_nodes=None):
    """
    BFS for finding path with minimum number of hops.
    """
    if avoid_nodes is None:
        avoid_nodes = set()
    else:
        avoid_nodes = set(avoid_nodes)

    # Validate inputs
    if start not in graph:
        raise ValueError(f"Start node '{start}' not found in graph")
    if goal not in graph:
        raise ValueError(f"Goal node '{goal}' not found in graph")

    from collections import deque
    
    queue = deque([(start, [start])])
    visited = {start}

    while queue:
        current, path = queue.popleft()

        if current == goal:
            # Calculate total distance
            total_distance = 0
            for i in range(len(path) - 1):
                for neighbor, weight in graph[path[i]]:
                    if neighbor == path[i + 1]:
                        total_distance += weight
                        break
            return path, total_distance

        # Skip avoided nodes (except start)
        if current in avoid_nodes and current != start:
            continue

        for neighbor, _ in graph.get(current, []):
            if neighbor not in visited:
                # Skip avoided nodes (except goal)
                if neighbor in avoid_nodes and neighbor != goal:
                    continue
                visited.add(neighbor)
                queue.append((neighbor, path + [neighbor]))

    return None, float('inf')