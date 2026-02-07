from typing import List, Dict, Any, Optional
from app import data
import heapq

def find_direct_route(start: str, destination: str) -> Optional[Dict[str, Any]]:
    """Find direct route between two stops"""
    routes = data.get_routes_between(start, destination)
    if routes:
        # Return the cheapest route
        return min(routes, key=lambda x: x["fare"])
    return None

def find_route(start: str, destination: str, mode: str = "fastest") -> List[Dict[str, Any]]:
    """
    Find route between two stops using Dijkstra's algorithm
    
    Modes:
    - fastest: minimize time
    - cheapest: minimize cost
    - shortest: minimize distance
    """
    # Get all stops and routes
    all_stops = {stop["name"]: stop for stop in data.get_all_stops()}
    all_routes = data.get_routes()
    
    # Create graph adjacency list
    graph = {stop: [] for stop in all_stops}
    
    for route in all_routes:
        stops = route["stops"]
        for i in range(len(stops)):
            for j in range(i + 1, len(stops)):
                stop_a = stops[i]
                stop_b = stops[j]
                
                # Weight based on mode
                if mode == "cheapest":
                    weight = route["fare"]
                elif mode == "fastest":
                    weight = route["duration_minutes"]
                else:  # shortest
                    weight = route["distance_km"]
                
                graph[stop_a].append({
                    "to": stop_b,
                    "route": route,
                    "weight": weight
                })
                
                # Bidirectional
                graph[stop_b].append({
                    "to": stop_a,
                    "route": route,
                    "weight": weight
                })
    
    # Dijkstra's algorithm
    distances = {stop: float('inf') for stop in all_stops}
    previous = {stop: None for stop in all_stops}
    route_info = {stop: None for stop in all_stops}
    
    distances[start] = 0
    pq = [(0, start)]
    
    while pq:
        current_dist, current_stop = heapq.heappop(pq)
        
        if current_dist > distances[current_stop]:
            continue
        
        if current_stop == destination:
            break
        
        for neighbor in graph[current_stop]:
            new_dist = current_dist + neighbor["weight"]
            
            if new_dist < distances[neighbor["to"]]:
                distances[neighbor["to"]] = new_dist
                previous[neighbor["to"]] = current_stop
                route_info[neighbor["to"]] = neighbor["route"]
                heapq.heappush(pq, (new_dist, neighbor["to"]))
    
    # Reconstruct path
    if distances[destination] == float('inf'):
        return []
    
    path = []
    current = destination
    
    while current is not None:
        prev = previous[current]
        if prev is not None:
            # Find the route used
            route = route_info[current]
            path.insert(0, {
                "from": prev,
                "to": current,
                "route": route
            })
        current = prev
    
    return path

def find_all_routes(start: str, destination: str, max_transfers: int = 2) -> List[List[Dict[str, Any]]]:
    """Find all possible routes with limited transfers"""
    # Simple implementation - for production use proper algorithm
    all_routes = []
    
    # Direct routes
    direct = find_direct_route(start, destination)
    if direct:
        all_routes.append([{
            "from": start,
            "to": destination,
            "route": direct
        }])
    
    # One transfer routes
    all_stops = data.get_all_stops()
    for stop in all_stops:
        stop_name = stop["name"]
        if stop_name not in [start, destination]:
            route1 = find_direct_route(start, stop_name)
            route2 = find_direct_route(stop_name, destination)
            if route1 and route2:
                all_routes.append([
                    {"from": start, "to": stop_name, "route": route1},
                    {"from": stop_name, "to": destination, "route": route2}
                ])
    
    return all_routes

def calculate_route_stats(route_steps: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Calculate total fare, duration, and distance for a route"""
    total_fare = 0
    total_duration = 0
    total_distance = 0
    
    for step in route_steps:
        route = step["route"]
        total_fare += route["fare"]
        total_duration += route["duration_minutes"]
        total_distance += route["distance_km"]
    
    return {
        "total_fare": total_fare,
        "total_duration": total_duration,
        "total_distance": total_distance,
        "steps": route_steps
    }