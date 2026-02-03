# map.py

import folium
from app.data import stops

# Center Accra
m = folium.Map(location=[5.6037, -0.1870], zoom_start=12)

# Add all stops
for s in stops.values():
    folium.Marker(
        [s["lat"], s["lon"]],
        popup=s["name"]
    ).add_to(m)

# Save map
m.save("map.html")

print("Map saved as map.html")
