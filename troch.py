from collections import defaultdict, deque

# Stops (nodes)
stops = {
    1: "Madina Zongo",
    2: "Circle",
    3: "Kaneshie",
    4: "Tema Station",
    5: "Lapaz",
    6: "Achimota",
    7: "Legon"
}

# Routes
routes = [
    {
        "id": 1,
        "name": "Madina–Circle",
        "stops": [1, 7, 2],
        "fare": 10
    },
    {
        "id": 2,
        "name": "Madina–Kaneshie",
        "stops": [1, 7, 3],
        "fare": 12
    },
    {
        "id": 3,
        "name": "Lapaz–Circle",
        "stops": [5, 6, 2],
        "fare": 8
    },
    {
        "id": 4,
        "name": "Circle–Tema Station",
        "stops": [2, 4],
        "fare": 7
    }
]

graph = defaultdict(list)

for route in routes:
    stops_list = route["stops"]
    for i in range(len(stops_list) - 1):
        start = stops_list[i]
        end = stops_list[i + 1]

        graph[start].append({
            "to": end,
            "route": route["name"],
            "fare": route["fare"]
        })

def find_route(start, destination):
    queue = deque()
    queue.append((start, [], 0))  # current, path, fare
    visited = set()

    while queue:
        current, path, total_fare = queue.popleft()

        if current == destination:
            return path, total_fare

        if current in visited:
            continue

        visited.add(current)

        for edge in graph[current]:
            queue.append((
                edge["to"],
                path + [(current, edge["to"], edge["route"])],
                total_fare + edge["fare"]
            ))

    return None, None


if __name__ == "__main__":
    path, fare = find_route(1, 4)  # Madina → Tema Station

    if path:
        print("Route found:")
        for step in path:
            print(f"{stops[step[0]]} → {stops[step[1]]} via {step[2]}")
        print("Estimated fare: GHS", fare)
    else:
        print("No route found")
