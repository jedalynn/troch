import React, { useState } from "react";
import "./index.css";
import MapView from "./MapView";

function App() {
  const [from, setFrom] = useState("");
  const [to, setTo] = useState("");
  const [routeData, setRouteData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [showMap, setShowMap] = useState(false);

  // Function called when user clicks FIND ROUTE
  const findRoute = async () => {
    if (!from || !to) {
      alert("Please enter both From and To locations");
      return;
    }

    setLoading(true);      // show loading
    setRouteData(null);    // clear previous results
    setShowMap(false);     // hide map if open

    try {
      const response = await fetch(
        `http://127.0.0.1:8000/route?start=${encodeURIComponent(from)}&end=${encodeURIComponent(to)}`
      );
      if (!response.ok) throw new Error("Network response not ok");

      const data = await response.json();
      setRouteData(data);  // save route data to state
    } catch (error) {
      alert("Error finding route. Check console.");
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  // Function to fill "From" with current location
  const useCurrentLocation = () => {
    if (!navigator.geolocation) {
      alert("Geolocation is not supported by your browser");
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        const coords = `${position.coords.latitude},${position.coords.longitude}`;
        setFrom(coords);
      },
      (error) => {
        alert("Unable to retrieve your location");
        console.error(error);
      }
    );
  };

  return (
    <div className="container">
      <h1>TROCH</h1>
      <p className="tagline">Move Smart in Accra</p>

      {/* From input + Use Current Location button */}
      <div style={{ display: "flex", gap: "10px", marginBottom: "15px" }}>
        <input
          type="text"
          placeholder="From (e.g. Madina Zongo)"
          value={from}
          onChange={(e) => setFrom(e.target.value)}
          style={{ flex: 1 }}
        />
        <button onClick={useCurrentLocation}>Use Current Location</button>
      </div>

      {/* To input */}
      <input
        type="text"
        placeholder="To (e.g. Tema Station)"
        value={to}
        onChange={(e) => setTo(e.target.value)}
      />

      <button onClick={findRoute}>FIND ROUTE</button>

      {/* Loading indicator */}
      {loading && <p>Finding best route…</p>}

      {/* Show route results */}
      {routeData && (
        <div className="route-results">
          <h2>Route Found</h2>
          <p>Estimated Fare: GHS {routeData.fare}</p>

          <ol>
            {routeData.path.map((step, index) => (
              <li key={index}>{step.description}</li>
            ))}
          </ol>

          <button onClick={() => setShowMap(true)}>VIEW ON MAP</button>
        </div>
      )}

      {/* Show map */}
      {showMap && (
        <MapView routeData={routeData} onClose={() => setShowMap(false)} />
      )}
    </div>
  );
}

export default App;
