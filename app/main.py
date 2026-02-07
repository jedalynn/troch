from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime
import math

app = FastAPI(title="Troch Ghana Transit", version="1.0.0")

# 9292 Black/White color scheme
COLORS = {
    "primary": "#000000",      # Black
    "secondary": "#FFFFFF",    # White
    "accent": "#0066CC",       # Blue accent
    "background": "#F8F9FA",
    "card": "#FFFFFF",
    "text_primary": "#000000",
    "text_secondary": "#666666",
    "text_light": "#999999",
    "border": "#E0E0E0",
    "trotro": "#D35400",       # Orange
    "taxi": "#27AE60",         # Green
    "bus": "#0066CC",          # Blue
    "walk": "#7F8C8D",         # Gray
    "current_location": "#E74C3C",  # Red for current location
    "success": "#2ECC71",      # Green for success
    "warning": "#F39C12",      # Orange for warnings
}

# Allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class Location(BaseModel):
    lat: float
    lng: float
    address: Optional[str] = None

class RouteRequest(BaseModel):
    from_location: str
    to_location: str
    from_coords: Optional[Location] = None
    to_coords: Optional[Location] = None
    departure_time: Optional[str] = None
    mode: Optional[str] = "all"

class RouteStep(BaseModel):
    step_number: int
    instruction: str
    transport_type: str  # walk, trotro, taxi, bus
    icon: str
    route_number: Optional[str] = None
    from_stop: str
    to_stop: str
    fare: float
    duration_minutes: int
    distance_km: float
    details: List[str]
    color: str
    warnings: Optional[List[str]] = None

class RouteResponse(BaseModel):
    id: str
    total_fare: float
    total_duration: int
    total_distance: float
    departure_time: str
    arrival_time: str
    steps: List[RouteStep]
    warnings: List[str]
    tips: List[str]

# Comprehensive Ghana Transit Data
GHANA_LOCATIONS = {
    # Accra Metro Areas
    "Accra Central": {"lat": 5.5550, "lng": -0.1976, "type": "district"},
    "Osu": {"lat": 5.5550, "lng": -0.1758, "type": "district"},
    "Cantonments": {"lat": 5.5736, "lng": -0.1744, "type": "district"},
    "Labone": {"lat": 5.5556, "lng": -0.1750, "type": "district"},
    
    # University Areas
    "University of Ghana (Legon)": {"lat": 5.6500, "lng": -0.1864, "type": "university"},
    "Academic City University": {"lat": 5.6918, "lng": -0.1820, "type": "university"},
    "Ashesi University": {"lat": 5.7611, "lng": -0.2278, "type": "university"},
    
    # Residential Areas with TroTro Stations
    "Adenta": {"lat": 5.6956, "lng": -0.1624, "type": "residential", "trotro_stations": ["Adenta Barrier"]},
    "Madina": {"lat": 5.6861, "lng": -0.1753, "type": "residential", "trotro_stations": ["Madina Zongo", "Madina Station"]},
    "Teshie": {"lat": 5.5833, "lng": -0.1000, "type": "residential", "trotro_stations": ["Teshie Junction"]},
    "Nungua": {"lat": 5.6000, "lng": -0.0667, "type": "residential", "trotro_stations": ["Nungua Barrier"]},
    "Tema": {"lat": 5.6667, "lng": -0.0167, "type": "city", "trotro_stations": ["Tema Station", "Community 1"]},
    
    # Major TroTro Stations
    "Circle Trotro Station": {"lat": 5.5574, "lng": -0.2005, "type": "trotro_station"},
    "37 Trotro Station": {"lat": 5.5953, "lng": -0.1870, "type": "trotro_station"},
    "Kaneshie Station": {"lat": 5.5500, "lng": -0.2333, "type": "trotro_station"},
    "Achimota Station": {"lat": 5.6150, "lng": -0.2350, "type": "trotro_station"},
    "Adenta Barrier": {"lat": 5.6960, "lng": -0.1630, "type": "trotro_station"},
    "Madina Zongo": {"lat": 5.6855, "lng": -0.1750, "type": "trotro_station"},
    "Madina Station": {"lat": 5.6870, "lng": -0.1770, "type": "trotro_station"},
    
    # Taxi Ranks
    "Madina Taxi Rank": {"lat": 5.6855, "lng": -0.1760, "type": "taxi_rank"},
    "Circle Taxi Rank": {"lat": 5.5570, "lng": -0.2000, "type": "taxi_rank"},
    "37 Taxi Rank": {"lat": 5.5950, "lng": -0.1865, "type": "taxi_rank"},
    
    # Landmarks
    "Kotoka Airport (ACC)": {"lat": 5.6052, "lng": -0.1674, "type": "airport"},
    "Accra Mall": {"lat": 5.6350, "lng": -0.1750, "type": "mall"},
    "West Hills Mall": {"lat": 5.5950, "lng": -0.2850, "type": "mall"},
}

# Ghana Transit Routes Database
TRANSIT_ROUTES = {
    # Adenta Routes
    "Adenta-Madina": {
        "type": "trotro",
        "number": "AD-MD",
        "stops": ["Adenta Barrier", "Madina Zongo"],
        "fare": 5.00,
        "duration": 15,
        "distance": 4.2,
        "frequency": "3-5 mins",
        "hours": "04:00-23:00",
        "color": COLORS["trotro"],
        "icon": "🚌"
    },
    
    # Madina Routes
    "Madina-Circle": {
        "type": "trotro",
        "number": "MD-CR",
        "stops": ["Madina Station", "Circle Trotro Station"],
        "fare": 8.00,
        "duration": 45,
        "distance": 12.5,
        "frequency": "5-10 mins",
        "hours": "04:00-22:00",
        "color": COLORS["trotro"],
        "icon": "🚌"
    },
    
    "Madina-37": {
        "type": "trotro",
        "number": "MD-37",
        "stops": ["Madina Zongo", "37 Trotro Station"],
        "fare": 7.00,
        "duration": 35,
        "distance": 10.0,
        "frequency": "5-7 mins",
        "hours": "04:00-22:00",
        "color": COLORS["trotro"],
        "icon": "🚌"
    },
    
    # Shared Taxi Routes
    "Madina-Academic City": {
        "type": "shared_taxi",
        "number": "TAXI-AC",
        "stops": ["Madina Taxi Rank", "Academic City University"],
        "fare": 6.00,
        "duration": 10,
        "distance": 2.5,
        "frequency": "2-3 mins",
        "hours": "05:00-23:00",
        "color": COLORS["taxi"],
        "icon": "🚖"
    },
    
    "Madina-Legon": {
        "type": "shared_taxi",
        "number": "TAXI-LG",
        "stops": ["Madina Taxi Rank", "University of Ghana (Legon)"],
        "fare": 8.00,
        "duration": 15,
        "distance": 4.0,
        "frequency": "3-5 mins",
        "hours": "05:00-23:00",
        "color": COLORS["taxi"],
        "icon": "🚖"
    },
    
    # Bus Routes
    "Circle-Airport": {
        "type": "bus",
        "number": "BUS-AIR",
        "stops": ["Circle Trotro Station", "Kotoka Airport (ACC)"],
        "fare": 10.00,
        "duration": 25,
        "distance": 8.0,
        "frequency": "15-20 mins",
        "hours": "06:00-22:00",
        "color": COLORS["bus"],
        "icon": "🚍"
    },
}

def calculate_distance(lat1, lng1, lat2, lng2):
    """Calculate distance between two coordinates in km"""
    R = 6371  # Earth's radius in km
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = math.sin(dlat/2) * math.sin(dlat/2) + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng/2) * math.sin(dlng/2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def find_nearest_location(lat, lng, location_type=None):
    """Find nearest location from coordinates"""
    nearest = None
    min_distance = float('inf')
    
    for name, data in GHANA_LOCATIONS.items():
        if location_type and data.get("type") != location_type:
            continue
            
        distance = calculate_distance(lat, lng, data["lat"], data["lng"])
        if distance < min_distance:
            min_distance = distance
            nearest = {"name": name, **data, "distance_km": distance}
    
    return nearest

def generate_route_steps(from_loc, to_loc):
    """Generate route steps based on locations"""
    steps = []
    step_number = 1
    
    # Example: Adenta to Academic City
    if "adenta" in from_loc.lower() and "academic" in to_loc.lower():
        steps = [
            {
                "step_number": step_number,
                "instruction": "Walk to Adenta Barrier trotro station",
                "transport_type": "walk",
                "icon": "🚶",
                "route_number": None,
                "from_stop": from_loc,
                "to_stop": "Adenta Barrier",
                "fare": 0.00,
                "duration_minutes": 5,
                "distance_km": 0.3,
                "details": [
                    "Exit your location and head to the main road",
                    "Look for the Adenta Barrier trotro station"
                ],
                "color": COLORS["walk"],
                "warnings": ["Watch for traffic when crossing"]
            },
            {
                "step_number": step_number + 1,
                "instruction": "Take trotro to Madina Zongo",
                "transport_type": "trotro",
                "icon": "🚌",
                "route_number": "AD-MD",
                "from_stop": "Adenta Barrier",
                "to_stop": "Madina Zongo",
                "fare": 5.00,
                "duration_minutes": 15,
                "distance_km": 4.2,
                "details": [
                    "Board a trotro with 'Adenta-Madina' sign",
                    "Pay GH₵5 exact fare",
                    "Tell conductor 'Zongo Junction'"
                ],
                "color": COLORS["trotro"],
                "warnings": ["Have exact change ready", "Avoid peak hours (7-9AM, 4-7PM)"]
            },
            {
                "step_number": step_number + 2,
                "instruction": "Walk to Madina Taxi Rank",
                "transport_type": "walk",
                "icon": "🚶",
                "route_number": None,
                "from_stop": "Madina Zongo",
                "to_stop": "Madina Taxi Rank",
                "fare": 0.00,
                "duration_minutes": 3,
                "distance_km": 0.2,
                "details": [
                    "Exit trotro at Zongo Junction",
                    "Walk 200m to the taxi rank"
                ],
                "color": COLORS["walk"],
                "warnings": ["Use pedestrian crossing"]
            },
            {
                "step_number": step_number + 3,
                "instruction": "Take shared taxi to Academic City",
                "transport_type": "shared_taxi",
                "icon": "🚖",
                "route_number": "TAXI-AC",
                "from_stop": "Madina Taxi Rank",
                "to_stop": "Academic City University",
                "fare": 6.00,
                "duration_minutes": 10,
                "distance_km": 2.5,
                "details": [
                    "Board shared taxi going to 'Cosway'",
                    "Pay GH₵6",
                    "Tell driver 'Academic City'"
                ],
                "color": COLORS["taxi"],
                "warnings": ["Confirm destination with driver"]
            },
            {
                "step_number": step_number + 4,
                "instruction": "Walk to your destination",
                "transport_type": "walk",
                "icon": "🚶",
                "route_number": None,
                "from_stop": "Academic City University",
                "to_stop": to_loc,
                "fare": 0.00,
                "duration_minutes": 2,
                "distance_km": 0.1,
                "details": [
                    "Enter through main gate",
                    "Proceed to your specific destination"
                ],
                "color": COLORS["walk"],
                "warnings": None
            }
        ]
    
    return steps

@app.get("/")
async def root():
    return {
        "app": "Troch Ghana Transit",
        "version": "2.0.0",
        "description": "9292-style transit app for Ghana",
        "status": "running",
        "endpoints": {
            "/": "API root",
            "/api/health": "Health check",
            "/api/locations": "Get all locations",
            "/api/autocomplete": "Location autocomplete",
            "/api/nearby": "Find nearby locations",
            "/api/plan": "Plan a route",
            "/api/routes": "Get all transit routes"
        }
    }

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "locations_count": len(GHANA_LOCATIONS),
        "routes_count": len(TRANSIT_ROUTES)
    }

@app.get("/api/locations")
async def get_locations(query: Optional[str] = None, type_filter: Optional[str] = None):
    """Get all locations or filtered by query/type"""
    filtered = {}
    
    for name, data in GHANA_LOCATIONS.items():
        if query and query.lower() not in name.lower():
            continue
        if type_filter and data.get("type") != type_filter:
            continue
        filtered[name] = data
    
    return {
        "success": True,
        "count": len(filtered),
        "locations": filtered
    }

@app.get("/api/autocomplete")
async def autocomplete(query: str, limit: int = 10):
    """Autocomplete location search"""
    suggestions = []
    
    for name, data in GHANA_LOCATIONS.items():
        if query.lower() in name.lower():
            suggestions.append({
                "name": name,
                "type": data.get("type"),
                "lat": data["lat"],
                "lng": data["lng"]
            })
        
        if len(suggestions) >= limit:
            break
    
    return {
        "success": True,
        "query": query,
        "suggestions": suggestions
    }

@app.get("/api/nearby")
async def find_nearby(lat: float, lng: float, radius_km: float = 2.0, type_filter: Optional[str] = None):
    """Find locations near given coordinates"""
    nearby = []
    
    for name, data in GHANA_LOCATIONS.items():
        if type_filter and data.get("type") != type_filter:
            continue
            
        distance = calculate_distance(lat, lng, data["lat"], data["lng"])
        if distance <= radius_km:
            nearby.append({
                "name": name,
                **data,
                "distance_km": round(distance, 2)
            })
    
    # Sort by distance
    nearby.sort(key=lambda x: x["distance_km"])
    
    return {
        "success": True,
        "from_coords": {"lat": lat, "lng": lng},
        "radius_km": radius_km,
        "count": len(nearby),
        "locations": nearby[:20]  # Limit results
    }

@app.get("/api/routes")
async def get_routes():
    """Get all available transit routes"""
    return {
        "success": True,
        "count": len(TRANSIT_ROUTES),
        "routes": TRANSIT_ROUTES
    }

@app.post("/api/plan")
async def plan_route(request: RouteRequest):
    """Plan a route between two locations"""
    try:
        # Use current location if provided
        if request.from_coords and request.from_coords.lat:
            nearest = find_nearest_location(request.from_coords.lat, request.from_coords.lng)
            from_loc = nearest["name"] if nearest else request.from_location
        else:
            from_loc = request.from_location
        
        # Use destination coordinates if provided
        if request.to_coords and request.to_coords.lat:
            nearest = find_nearest_location(request.to_coords.lat, request.to_coords.lng)
            to_loc = nearest["name"] if nearest else request.to_location
        else:
            to_loc = request.to_location
        
        # Generate route steps
        steps = generate_route_steps(from_loc, to_loc)
        
        if not steps:
            return {
                "success": False,
                "message": f"No route found between {from_loc} and {to_loc}",
                "suggestion": "Try using more specific location names"
            }
        
        # Calculate totals
        total_fare = sum(step["fare"] for step in steps)
        total_duration = sum(step["duration_minutes"] for step in steps)
        total_distance = sum(step["distance_km"] for step in steps)
        
        # Generate route ID
        route_id = f"troch_{hash(from_loc + to_loc) % 10000:04d}"
        
        # Calculate times
        departure_time = request.departure_time or datetime.now().strftime("%H:%M")
        
        # Create response
        return {
            "success": True,
            "route": {
                "id": route_id,
                "from": from_loc,
                "to": to_loc,
                "total_fare": round(total_fare, 2),
                "total_duration": total_duration,
                "total_distance": round(total_distance, 2),
                "departure_time": departure_time,
                "arrival_time": "Add duration to departure",
                "steps": steps,
                "warnings": [
                    "Fares are approximate and may vary",
                    "Travel times are estimates and depend on traffic",
                    "Always have exact change ready",
                    "Confirm destination with driver before boarding"
                ],
                "tips": [
                    "Avoid rush hours (7-9AM, 4-7PM) for faster travel",
                    "Download mobile money apps for easier payments",
                    "Keep valuables secure while traveling",
                    "Ask locals for help if unsure"
                ]
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Route planning error: {str(e)}")

# Test endpoint with current location simulation
@app.get("/api/test/current-location")
async def test_current_location(lat: float = 5.6956, lng: float = -0.1624):
    """Test current location feature"""
    nearest = find_nearest_location(lat, lng)
    
    return {
        "success": True,
        "current_coords": {"lat": lat, "lng": lng},
        "nearest_location": nearest,
        "nearby_stations": await find_nearby(lat, lng, 1.0, "trotro_station")
    }