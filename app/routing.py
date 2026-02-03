from app.data import stops  # make sure this points to your stops with lat/lon

def find_route(start, end):
    """
    Example function to return a route with steps + fare + lat/lon
    """
    # Example hardcoded route (replace with your actual route logic)
    route_steps = [
        {"description": f"Walk to {start} stop (3 min)", "lat": stops[start]["lat"], "lon": stops[start]["lon"]},
        {"description": f"Take Trotro {start} → Circle (GHS 8)", "lat": stops["Circle"]["lat"], "lon": stops["Circle"]["lon"]},
        {"description": "Transfer at Circle", "lat": stops["Circle"]["lat"], "lon": stops["Circle"]["lon"]},
        {"description": f"Take Bus Circle → {end} (GHS 19)", "lat": stops[end]["lat"], "lon": stops[end]["lon"]},
    ]

    total_fare = 27  # example, you can calculate dynamically

    return {"path": route_steps, "fare": total_fare}
