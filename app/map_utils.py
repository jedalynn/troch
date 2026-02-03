# app/map_utils.py

import folium
from app.data import stops
from app.routing import find_route

def generate_route_map(start_id, end_id):
    path, fare = find_route(start_id, end_id)

    # Center Accra
    m = folium.Map(location=[5.6037, -0.1870], zoom_start=12)

    # Add markers
    for sid, s in stops.items():
        folium.Marker(
            [s["lat"], s["lon"]],
            popup=s["name"]
        ).add_to(m)

    # Draw route
    if path:
        coords = []
        for step in path:
            coords.append([
                stops[step[0]]["lat"],
                stops[step[0]]["lon"]
            ])
        coords.append([
            stops[end_id]["lat"],
            stops[end_id]["lon"]
        ])

        folium.PolyLine(
            locations=coords,
            tooltip=f"Estimated fare: GHS {fare}"
        ).add_to(m)

    return m
