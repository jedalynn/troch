import React, { useState, useEffect, useRef } from 'react';
import './index.css';

function App() {
  const [from, setFrom] = useState('');
  const [to, setTo] = useState('');
  const [fromSuggestions, setFromSuggestions] = useState([]);
  const [toSuggestions, setToSuggestions] = useState([]);
  const [route, setRoute] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [usingCurrentLocation, setUsingCurrentLocation] = useState(false);
  const [locationError, setLocationError] = useState('');
  
  const API_URL = 'http://localhost:8000';
  const fromInputRef = useRef(null);
  const toInputRef = useRef(null);

  // Get current location
  const getCurrentLocation = () => {
    if (!navigator.geolocation) {
      setLocationError('Geolocation is not supported by your browser');
      return;
    }

    setLocationError('');
    setUsingCurrentLocation(true);
    
    navigator.geolocation.getCurrentPosition(
      async (position) => {
        try {
          const { latitude, longitude } = position.coords;
          
          // Find nearest location
          const response = await fetch(
            `${API_URL}/api/nearby?lat=${latitude}&lng=${longitude}&radius_km=1`
          );
          
          if (response.ok) {
            const data = await response.json();
            if (data.locations && data.locations.length > 0) {
              setFrom(data.locations[0].name);
              setUsingCurrentLocation(false);
            } else {
              setLocationError('No nearby locations found');
              setUsingCurrentLocation(false);
            }
          }
        } catch (err) {
          setLocationError('Failed to find nearby locations');
          setUsingCurrentLocation(false);
        }
      },
      (error) => {
        let errorMessage = 'Unable to get your location';
        switch(error.code) {
          case error.PERMISSION_DENIED:
            errorMessage = 'Location permission denied. Please enable location services.';
            break;
          case error.POSITION_UNAVAILABLE:
            errorMessage = 'Location information unavailable.';
            break;
          case error.TIMEOUT:
            errorMessage = 'Location request timed out.';
            break;
        }
        setLocationError(errorMessage);
        setUsingCurrentLocation(false);
      },
      {
        enableHighAccuracy: true,
        timeout: 10000,
        maximumAge: 0
      }
    );
  };

  // Handle input changes with debounced autocomplete
  useEffect(() => {
    const fetchSuggestions = async (query, setSuggestions) => {
      if (query.length < 2) {
        setSuggestions([]);
        return;
      }

      try {
        const response = await fetch(`${API_URL}/api/autocomplete?query=${encodeURIComponent(query)}`);
        if (response.ok) {
          const data = await response.json();
          setSuggestions(data.suggestions || []);
        }
      } catch (err) {
        console.error('Autocomplete error:', err);
      }
    };

    const fromTimer = setTimeout(() => {
      if (from.length >= 2) fetchSuggestions(from, setFromSuggestions);
    }, 300);

    const toTimer = setTimeout(() => {
      if (to.length >= 2) fetchSuggestions(to, setToSuggestions);
    }, 300);

    return () => {
      clearTimeout(fromTimer);
      clearTimeout(toTimer);
    };
  }, [from, to]);

  const selectSuggestion = (field, suggestion) => {
    if (field === 'from') {
      setFrom(suggestion.name);
      setFromSuggestions([]);
      if (fromInputRef.current) fromInputRef.current.focus();
    } else {
      setTo(suggestion.name);
      setToSuggestions([]);
      if (toInputRef.current) toInputRef.current.focus();
    }
  };

  const searchRoute = async () => {
    if (!from.trim() || !to.trim()) {
      setError('Please enter both starting point and destination');
      return;
    }

    if (from === to) {
      setError('Starting point and destination cannot be the same');
      return;
    }

    setLoading(true);
    setError('');
    setRoute(null);
    setFromSuggestions([]);
    setToSuggestions([]);

    try {
      const response = await fetch(`${API_URL}/api/plan`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          from_location: from,
          to_location: to,
          departure_time: new Date().toLocaleTimeString('en-GB', { 
            hour: '2-digit', 
            minute: '2-digit',
            hour12: false 
          }),
          mode: "all"
        }),
      });

      const data = await response.json();

      if (data.success && data.route) {
        setRoute(data.route);
      } else {
        setError(data.message || 'No route found. Try different locations.');
      }
    } catch (err) {
      console.error('Route planning error:', err);
      setError('Failed to connect to server. Please check your internet connection and try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      searchRoute();
    }
  };

  const swapLocations = () => {
    const temp = from;
    setFrom(to);
    setTo(temp);
  };

  const formatCurrency = (amount) => {
    return `GH₵ ${amount.toFixed(2)}`;
  };

  const formatDuration = (minutes) => {
    const hours = Math.floor(minutes / 60);
    const mins = minutes % 60;
    if (hours > 0) {
      return `${hours}h ${mins}m`;
    }
    return `${mins}m`;
  };

  const getTransportLabel = (type) => {
    switch(type) {
      case 'walk': return 'Walk';
      case 'trotro': return 'Trotro';
      case 'shared_taxi': return 'Shared Taxi';
      case 'taxi': return 'Taxi';
      case 'bus': return 'Bus';
      default: return type;
    }
  };

  // Sample routes for quick testing
  const sampleRoutes = [
    {
      from: "Adenta",
      to: "Academic City University",
      description: "Test the main route with transfers"
    },
    {
      from: "37 Trotro Station",
      to: "Circle Trotro Station",
      description: "Direct trotro route"
    },
    {
      from: "Kotoka Airport (ACC)",
      to: "University of Ghana (Legon)",
      description: "From airport to university"
    },
    {
      from: "Accra Central",
      to: "Tema",
      description: "Inter-city travel"
    }
  ];

  const loadSampleRoute = (sample) => {
    setFrom(sample.from);
    setTo(sample.to);
    // Auto-search after a delay
    setTimeout(searchRoute, 100);
  };

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <div className="header-content">
          <div className="app-title">
            <h1>🚌 TROCH GHANA</h1>
            <span className="app-version">v2.0</span>
          </div>
          <p className="app-subtitle">Your smart transit guide across Ghana</p>
        </div>
      </header>

      {/* Main Search Section */}
      <section className="search-section">
        <div className="search-inputs">
          {/* From Input */}
          <div className="input-group">
            <div className="input-label">
              <span className="icon">📍</span>
              FROM
            </div>
            <div className={`input-wrapper ${error && !from ? 'has-error' : ''}`}>
              <div className="input-main">
                <span className="input-icon">🏠</span>
                <input
                  ref={fromInputRef}
                  type="text"
                  className="input-field"
                  value={from}
                  onChange={(e) => setFrom(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Current location or address"
                  disabled={usingCurrentLocation}
                />
              </div>
              <div className="input-actions">
                <button 
                  className={`action-button ${usingCurrentLocation ? 'active' : ''}`}
                  onClick={getCurrentLocation}
                  title="Use current location"
                  disabled={usingCurrentLocation}
                >
                  {usingCurrentLocation ? '📍' : '📍'}
                </button>
                {from && (
                  <button 
                    className="action-button"
                    onClick={() => setFrom('')}
                    title="Clear"
                  >
                    ✕
                  </button>
                )}
              </div>
            </div>
            
            {/* Current Location Error */}
            {locationError && (
              <div style={{ 
                marginTop: '8px', 
                fontSize: '12px', 
                color: '#E74C3C',
                display: 'flex',
                alignItems: 'center',
                gap: '4px'
              }}>
                <span>⚠️</span>
                <span>{locationError}</span>
              </div>
            )}

            {/* From Suggestions */}
            {fromSuggestions.length > 0 && (
              <div className="suggestions-dropdown">
                {fromSuggestions.map((suggestion, index) => (
                  <div
                    key={`from-${index}`}
                    className="suggestion-item"
                    onClick={() => selectSuggestion('from', suggestion)}
                  >
                    <span className="suggestion-icon">
                      {suggestion.type === 'trotro_station' ? '🚌' : 
                       suggestion.type === 'taxi_rank' ? '🚖' : 
                       suggestion.type === 'airport' ? '✈️' : '📍'}
                    </span>
                    <div className="suggestion-content">
                      <div className="suggestion-name">{suggestion.name}</div>
                      <div className="suggestion-type">{suggestion.type}</div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Swap Button */}
          <div className="swap-button">
            <button onClick={swapLocations} title="Swap locations">
              ⇄
            </button>
          </div>

          {/* To Input */}
          <div className="input-group">
            <div className="input-label">
              <span className="icon">🎯</span>
              TO
            </div>
            <div className={`input-wrapper ${error && !to ? 'has-error' : ''}`}>
              <div className="input-main">
                <span className="input-icon">🏁</span>
                <input
                  ref={toInputRef}
                  type="text"
                  className="input-field"
                  value={to}
                  onChange={(e) => setTo(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Destination or address"
                />
              </div>
              <div className="input-actions">
                {to && (
                  <button 
                    className="action-button"
                    onClick={() => setTo('')}
                    title="Clear"
                  >
                    ✕
                  </button>
                )}
              </div>
            </div>

            {/* To Suggestions */}
            {toSuggestions.length > 0 && (
              <div className="suggestions-dropdown">
                {toSuggestions.map((suggestion, index) => (
                  <div
                    key={`to-${index}`}
                    className="suggestion-item"
                    onClick={() => selectSuggestion('to', suggestion)}
                  >
                    <span className="suggestion-icon">
                      {suggestion.type === 'university' ? '🎓' : 
                       suggestion.type === 'mall' ? '🛒' : 
                       suggestion.type === 'airport' ? '✈️' : '📍'}
                    </span>
                    <div className="suggestion-content">
                      <div className="suggestion-name">{suggestion.name}</div>
                      <div className="suggestion-type">{suggestion.type}</div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Error Message */}
        {error && (
          <div className="error-message">
            <span className="error-icon">⚠️</span>
            <div className="error-content">
              <h4>Unable to plan route</h4>
              <p>{error}</p>
            </div>
          </div>
        )}

        {/* Search Button */}
        <div className="search-button-container">
          <button 
            className="search-button"
            onClick={searchRoute}
            disabled={loading || !from || !to || usingCurrentLocation}
          >
            {loading ? (
              <>
                <span className="icon">⏳</span>
                PLANNING ROUTE...
              </>
            ) : (
              <>
                <span className="icon">🚍</span>
                FIND MY ROUTE
              </>
            )}
          </button>
        </div>
      </section>

      {/* Results or Welcome Screen */}
      <section className="results-container">
        {loading ? (
          <div className="loading-container">
            <div className="loading-spinner"></div>
            <p>Finding the best route for you...</p>
          </div>
        ) : route ? (
          <>
            {/* Route Summary */}
            <div className="route-summary">
              <div className="summary-header">
                <div className="route-title">
                  <h2>{route.from} → {route.to}</h2>
                  <p className="route-subtitle">
                    <span className="icon">⏰</span>
                    Depart: {route.departure_time} • Arrive: {route.arrival_time}
                  </p>
                </div>
                <div className="total-fare">
                  <span className="icon">💰</span>
                  {formatCurrency(route.total_fare)}
                </div>
              </div>

              <div className="route-stats">
                <div className="stat-item">
                  <div className="stat-value">
                    <span className="icon">⏱️</span>
                    {formatDuration(route.total_duration)}
                  </div>
                  <div className="stat-label">TOTAL TIME</div>
                </div>
                <div className="stat-item">
                  <div className="stat-value">
                    <span className="icon">📏</span>
                    {route.total_distance.toFixed(1)} km
                  </div>
                  <div className="stat-label">DISTANCE</div>
                </div>
                <div className="stat-item">
                  <div className="stat-value">
                    <span className="icon">🔄</span>
                    {route.steps.filter(s => s.transport_type !== 'walk').length - 1}
                  </div>
                  <div className="stat-label">TRANSFERS</div>
                </div>
              </div>

              {/* Route Steps */}
              <div className="route-steps">
                {route.steps.map((step) => (
                  <div key={step.step_number} className="step-card">
                    <div className="step-header">
                      <div className="step-number">{step.step_number}</div>
                      <div className={`transport-icon ${step.transport_type}`}>
                        {step.icon}
                      </div>
                      <div className="step-info">
                        <div className="step-instruction">
                          {step.instruction}
                          {step.route_number && (
                            <span className="route-badge">{step.route_number}</span>
                          )}
                        </div>
                      </div>
                    </div>
                    
                    <div className="step-details">
                      {step.details.map((detail, idx) => (
                        <div key={idx} className="detail-item">
                          {detail}
                        </div>
                      ))}
                    </div>

                    <div className="step-meta">
                      <div className="meta-item">
                        <span className="icon">💰</span>
                        {formatCurrency(step.fare)}
                      </div>
                      <div className="meta-item">
                        <span className="icon">⏱️</span>
                        {formatDuration(step.duration_minutes)}
                      </div>
                      <div className="meta-item">
                        <span className="icon">📏</span>
                        {step.distance_km.toFixed(1)} km
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Warnings */}
            {route.warnings && route.warnings.length > 0 && (
              <div className="warnings-section">
                <h3>
                  <span className="icon">⚠️</span>
                  Important Warnings
                </h3>
                {route.warnings.map((warning, idx) => (
                  <div key={idx} className="warning-item">
                    <span className="icon">•</span>
                    {warning}
                  </div>
                ))}
              </div>
            )}

            {/* Tips */}
            {route.tips && route.tips.length > 0 && (
              <div className="tips-section">
                <h3>
                  <span className="icon">💡</span>
                  Travel Tips
                </h3>
                {route.tips.map((tip, idx) => (
                  <div key={idx} className="tip-item">
                    <span className="icon">✓</span>
                    {tip}
                  </div>
                ))}
              </div>
            )}
          </>
        ) : (
          <div className="welcome-screen">
            <div className="welcome-icon">🚌</div>
            <h2>Welcome to Troch Ghana</h2>
            <p>
              Plan your journey across Accra with detailed trotro, taxi, and bus routes. 
              Get exact fares, transfer instructions, and travel tips.
            </p>

            {/* Sample Routes */}
            <div className="sample-routes">
              <h3>Try these sample routes:</h3>
              <div className="sample-buttons">
                {sampleRoutes.map((sample, idx) => (
                  <button
                    key={idx}
                    className="sample-button"
                    onClick={() => loadSampleRoute(sample)}
                  >
                    <span className="icon">📍</span>
                    <div>
                      <div style={{ fontWeight: '700', marginBottom: '4px' }}>
                        {sample.from} → {sample.to}
                      </div>
                      <div style={{ fontSize: '12px', color: 'var(--gray-600)' }}>
                        {sample.description}
                      </div>
                    </div>
                  </button>
                ))}
              </div>
            </div>

            {/* Features */}
            <div className="features-section">
              <h3>
                <span className="icon">✨</span>
                Key Features
              </h3>
              <ul className="features-list">
                <li className="feature-item">Current location detection</li>
                <li className="feature-item">Exact trotro/taxi/bus fares</li>
                <li className="feature-item">Step-by-step instructions</li>
                <li className="feature-item">What to tell the driver</li>
                <li className="feature-item">Walking directions between stops</li>
                <li className="feature-item">Travel tips & warnings</li>
                <li className="feature-item">Works offline-ready</li>
              </ul>
            </div>
          </div>
        )}
      </section>

      {/* Footer */}
      <footer className="footer">
        <p>© 2024 Troch Ghana Transit System</p>
        <p>Designed for easy navigation across Ghana's transit network</p>
      </footer>
    </div>
  );
}

export default App;