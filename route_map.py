# route_map.py

import folium
from app.data import stops
from app.routing import find_route

# Choose start and end (IDs)
START_ID = 1   # Madina Zongo
END_ID = 4     # Tema Station

# Find route
path, fare = find_route(START_ID, END_ID)

# Center map on Accra
m = folium.Map(location=[5.6037, -0.1870], zoom_start=12)

# Add all stops as markers
for sid, s in stops.items():
    folium.Marker(
        [s["lat"], s["lon"]],
        popup=s["name"]
    ).add_to(m)

# Draw route line if found
if path:
    coordinates = []
    for step in path:
        stop_id = step[0]
        coordinates.append([
            stops[stop_id]["lat"],
            stops[stop_id]["lon"]
        ])

    # Add final destination
    coordinates.append([
        stops[END_ID]["lat"],
        stops[END_ID]["lon"]
    ])

    folium.PolyLine(
        locations=coordinates,
        tooltip=f"Estimated fare: GHS {fare}"
    ).add_to(m)

# Save map
m.save("route_map.html")

print("Route map saved as route_map.html")
