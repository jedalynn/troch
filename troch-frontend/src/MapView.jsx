import React, { useEffect, useRef } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// Fix for default Leaflet icons in React
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: require('leaflet/dist/images/marker-icon-2x.png'),
  iconUrl: require('leaflet/dist/images/marker-icon.png'),
  shadowUrl: require('leaflet/dist/images/marker-shadow.png'),
});

const MapView = ({ from, to, route, allStops }) => {
  const mapRef = useRef(null);
  const mapInstance = useRef(null);
  const markersRef = useRef([]);
  const polylinesRef = useRef([]);

  useEffect(() => {
    // Initialize map if not already initialized
    if (!mapInstance.current) {
      mapInstance.current = L.map(mapRef.current).setView([7.9465, -1.0232], 7); // Center on Ghana
      
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19,
      }).addTo(mapInstance.current);
    }

    // Clear previous markers and polylines
    markersRef.current.forEach(marker => marker.remove());
    markersRef.current = [];
    
    polylinesRef.current.forEach(polyline => polyline.remove());
    polylinesRef.current = [];

    // Add markers for all stops
    allStops.forEach(stop => {
      if (stop.lat && stop.lng) {
        const marker = L.marker([stop.lat, stop.lng])
          .addTo(mapInstance.current)
          .bindPopup(`<b>${stop.name}</b><br>${stop.type || 'Stop'}`);
        
        markersRef.current.push(marker);
      }
    });

    // If we have a route, highlight it
    if (route && route.steps) {
      const routeCoordinates = [];
      
      route.steps.forEach(step => {
        // Find coordinates for from and to stops
        const fromStop = allStops.find(s => s.name === step.from);
        const toStop = allStops.find(s => s.name === step.to);
        
        if (fromStop && toStop) {
          // Add line for this step
          const polyline = L.polyline([
            [fromStop.lat, fromStop.lng],
            [toStop.lat, toStop.lng]
          ], {
            color: '#667eea',
            weight: 4,
            opacity: 0.7,
            dashArray: step.route?.transport_type === 'tro-tro' ? '10, 10' : null
          }).addTo(mapInstance.current)
          .bindPopup(`<b>${step.route?.name}</b><br>${step.from} → ${step.to}<br>${step.route?.company}`);
          
          polylinesRef.current.push(polyline);
          
          // Add to route coordinates for bounds
          if (!routeCoordinates.some(c => c[0] === fromStop.lat && c[1] === fromStop.lng)) {
            routeCoordinates.push([fromStop.lat, fromStop.lng]);
          }
          if (!routeCoordinates.some(c => c[0] === toStop.lat && c[1] === toStop.lng)) {
            routeCoordinates.push([toStop.lat, toStop.lng]);
          }
          
          // Highlight start and end with special markers
          const isStart = step.from === from;
          const isEnd = step.to === to;
          
          if (isStart || isEnd) {
            const stop = isStart ? fromStop : toStop;
            const icon = L.divIcon({
              html: `<div style="
                background: ${isStart ? '#4CAF50' : '#F44336'};
                color: white;
                width: 30px;
                height: 30px;
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                font-weight: bold;
                border: 3px solid white;
                box-shadow: 0 2px 5px rgba(0,0,0,0.3);
              ">${isStart ? 'S' : 'E'}</div>`,
              iconSize: [30, 30],
              className: ''
            });
            
            const specialMarker = L.marker([stop.lat, stop.lng], { icon })
              .addTo(mapInstance.current)
              .bindPopup(`<b>${isStart ? 'Start' : 'End'}: ${stop.name}</b>`);
            
            markersRef.current.push(specialMarker);
          }
        }
      });
      
      // Fit map to show the entire route
      if (routeCoordinates.length > 0) {
        const bounds = L.latLngBounds(routeCoordinates);
        mapInstance.current.fitBounds(bounds, { padding: [50, 50] });
      }
    } else if (from && to) {
      // Just show from and to if no route selected
      const fromStop = allStops.find(s => s.name === from);
      const toStop = allStops.find(s => s.name === to);
      
      if (fromStop && toStop) {
        const bounds = L.latLngBounds([
          [fromStop.lat, fromStop.lng],
          [toStop.lat, toStop.lng]
        ]);
        mapInstance.current.fitBounds(bounds, { padding: [50, 50] });
      }
    }

    // Cleanup function
    return () => {
      // Don't remove map instance on cleanup, only markers and polylines
      markersRef.current.forEach(marker => marker.remove());
      polylinesRef.current.forEach(polyline => polyline.remove());
    };
  }, [from, to, route, allStops]);

  return (
    <div className="map-view">
      <div 
        ref={mapRef} 
        style={{ 
          height: '400px', 
          borderRadius: '10px',
          border: '2px solid #ddd'
        }}
      />
      <div className="map-legend">
        <div className="legend-item">
          <div className="legend-color" style={{ background: '#4CAF50' }}></div>
          <span>Start Point</span>
        </div>
        <div className="legend-item">
          <div className="legend-color" style={{ background: '#F44336' }}></div>
          <span>End Point</span>
        </div>
        <div className="legend-item">
          <div className="legend-color" style={{ background: '#667eea' }}></div>
          <span>Bus Route</span>
        </div>
        <div className="legend-item">
          <div className="legend-color" style={{ 
            background: '#667eea',
            border: '2px dashed #667eea',
            background: 'transparent'
          }}></div>
          <span>Tro-tro Route</span>
        </div>
      </div>
    </div>
  );
};

export default MapView;