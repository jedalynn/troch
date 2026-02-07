import json
from typing import List, Dict, Any
import os

# Sample Ghana transit data
GHANA_STOPS = [
    {"id": 1, "name": "Accra", "type": "city", "lat": 5.6037, "lng": -0.1870},
    {"id": 2, "name": "Kumasi", "type": "city", "lat": 6.6885, "lng": -1.6244},
    {"id": 3, "name": "Cape Coast", "type": "city", "lat": 5.1315, "lng": -1.2795},
    {"id": 4, "name": "Takoradi", "type": "city", "lat": 4.9016, "lng": -1.7831},
    {"id": 5, "name": "Tamale", "type": "city", "lat": 9.4254, "lng": -0.8400},
    {"id": 6, "name": "Tema", "type": "city", "lat": 5.6667, "lng": -0.0167},
    {"id": 7, "name": "Sunyani", "type": "city", "lat": 7.3400, "lng": -2.3300},
    {"id": 8, "name": "Ho", "type": "city", "lat": 6.6000, "lng": 0.4667},
    {"id": 9, "name": "Koforidua", "type": "city", "lat": 6.0833, "lng": -0.2500},
    {"id": 10, "name": "Bolgatanga", "type": "city", "lat": 10.7856, "lng": -0.8514},
]

GHANA_ROUTES = [
    {
        "id": 1,
        "name": "Accra-Kumasi Express",
        "stops": ["Accra", "Kumasi"],
        "transport_type": "bus",
        "company": "STC",
        "fare": 65.0,
        "duration_minutes": 270,
        "distance_km": 250
    },
    {
        "id": 2,
        "name": "Accra-Cape Coast",
        "stops": ["Accra", "Cape Coast"],
        "transport_type": "bus",
        "company": "VIP",
        "fare": 30.0,
        "duration_minutes": 150,
        "distance_km": 144
    },
    {
        "id": 3,
        "name": "Accra-Takoradi",
        "stops": ["Accra", "Takoradi"],
        "transport_type": "bus",
        "company": "Metro Mass",
        "fare": 25.0,
        "duration_minutes": 210,
        "distance_km": 218
    },
    {
        "id": 4,
        "name": "Kumasi-Tamale",
        "stops": ["Kumasi", "Tamale"],
        "transport_type": "bus",
        "company": "STC",
        "fare": 85.0,
        "duration_minutes": 360,
        "distance_km": 400
    },
    {
        "id": 5,
        "name": "Accra-Tema",
        "stops": ["Accra", "Tema"],
        "transport_type": "tro-tro",
        "company": "Local",
        "fare": 8.0,
        "duration_minutes": 45,
        "distance_km": 25
    },
    {
        "id": 6,
        "name": "Kumasi-Sunyani",
        "stops": ["Kumasi", "Sunyani"],
        "transport_type": "bus",
        "company": "VIP",
        "fare": 35.0,
        "duration_minutes": 120,
        "distance_km": 105
    },
    {
        "id": 7,
        "name": "Accra-Koforidua",
        "stops": ["Accra", "Koforidua"],
        "transport_type": "tro-tro",
        "company": "Local",
        "fare": 15.0,
        "duration_minutes": 90,
        "distance_km": 85
    },
    {
        "id": 8,
        "name": "Cape Coast-Takoradi",
        "stops": ["Cape Coast", "Takoradi"],
        "transport_type": "bus",
        "company": "STC",
        "fare": 20.0,
        "duration_minutes": 60,
        "distance_km": 74
    },
]

def get_all_stops() -> List[Dict[str, Any]]:
    """Get all available stops"""
    return GHANA_STOPS

def search_stops(query: str) -> List[Dict[str, Any]]:
    """Search stops by name (case-insensitive)"""
    query = query.lower()
    return [stop for stop in GHANA_STOPS if query in stop["name"].lower()]

def get_stop_by_name(name: str) -> Dict[str, Any]:
    """Get stop by name"""
    for stop in GHANA_STOPS:
        if stop["name"].lower() == name.lower():
            return stop
    return None

def get_routes() -> List[Dict[str, Any]]:
    """Get all routes"""
    return GHANA_ROUTES

def get_routes_between(start: str, end: str) -> List[Dict[str, Any]]:
    """Get direct routes between two stops"""
    results = []
    for route in GHANA_ROUTES:
        if start in route["stops"] and end in route["stops"]:
            results.append(route)
    return results

def get_routes_from_stop(stop_name: str) -> List[Dict[str, Any]]:
    """Get all routes that include a specific stop"""
    return [route for route in GHANA_ROUTES if stop_name in route["stops"]]