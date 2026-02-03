# app/data.py

stops = {
    1: {"name": "Madina Zongo", "lat": 5.645, "lon": -0.198},
    2: {"name": "Circle", "lat": 5.556, "lon": -0.196},
    3: {"name": "Kaneshie", "lat": 5.565, "lon": -0.201},
    4: {"name": "Tema Station", "lat": 5.669, "lon": 0.016},
    5: {"name": "Lapaz", "lat": 5.617, "lon": -0.203},
    6: {"name": "Achimota", "lat": 5.611, "lon": -0.223},
    7: {"name": "Legon", "lat": 5.650, "lon": -0.187}
}

routes = [
    {"id": 1, "name": "Madina–Circle", "stops": [1, 7, 2], "fare": 10},
    {"id": 2, "name": "Madina–Kaneshie", "stops": [1, 7, 3], "fare": 12},
    {"id": 3, "name": "Lapaz–Circle", "stops": [5, 6, 2], "fare": 8},
    {"id": 4, "name": "Circle–Tema Station", "stops": [2, 4], "fare": 7}
]
