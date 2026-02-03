import React from "react";
import { MapContainer, TileLayer, Polyline, Marker, Popup } from "react-leaflet";
import "leaflet/dist/leaflet.css";

function MapView({ routeData, onClose }) {
  if (!routeData) return null;

  const positions = routeData.path.map((step) => [step.lat, step.lon]);

  return (
    <div style={{ height: "500px", marginTop: "20px" }}>
      <MapContainer center={positions[0]} zoom={12} style={{ height: "100%" }}>
        <TileLayer
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          attribution="&copy; OpenStreetMap contributors"
        />

        <Polyline positions={positions} color="green" />

        {positions.map((pos, idx) => (
          <Marker key={idx} position={pos}>
            <Popup>{routeData.path[idx].description}</Popup>
          </Marker>
        ))}
      </MapContainer>

      <button onClick={onClose} style={{ marginTop: "10px", width: "100%" }}>
        Close Map
      </button>
    </div>
  );
}

export default MapView;
