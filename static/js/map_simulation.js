/*
============================================
FILE: static/js/map_simulation.js
PURPOSE: Leaflet map setup + simulation mode (animated buses along routes)
AUTHOR: Grace Pranto Bairagee (ID: 20234103237) - Real-time & Maps Specialist
CONTRIBUTORS:
  - Nahid Hassan (ID: 20234103211) - Legend UI
  - Afroza Hoque Rimu (ID: 20234103239) - Edge case handling
============================================
*/

// ============================================
// MAP MANAGER - Central controller for both tabs
// AUTHOR: Grace Pranto Bairagee
// ============================================
const MapManager = {
    map: null,
    currentTab: 'simulation',
    buses: [],
    busMarkers: {},        // { busId: L.marker }
    routeLines: {},        // { busId: L.polyline }
    stopMarkers: [],       // [L.circleMarker, ...]
    simulationInterval: null,
    realtimeInterval: null,
    simulationState: {},   // { busId: { stopIndex, progress } }

    // ============================================
    // INITIALIZE MAP
    // ============================================
    init(buses) {
        this.buses = buses;
        this.cleanup();

        // Create Leaflet map centered on BUBT
        const mapDiv = document.getElementById('map');
        mapDiv.innerHTML = '';  // Clear any previous content

        this.map = L.map('map').setView([23.8123, 90.3654], 12);

        // Add OpenStreetMap tiles
        L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png', {
            attribution: '© OpenStreetMap contributors © CARTO',
            subdomains: 'abcd',
            maxZoom: 20,
        }).addTo(this.map);

        // Draw routes and stops for all buses
        this.drawRoutes();
        this.drawStops();
        this.drawBuses();
        this.drawLegend();

        // Start the appropriate mode
        if (this.currentTab === 'simulation') {
            this.startSimulation();
        } else {
            this.startRealtime();
        }

        console.log('[MAP] Initialized with', buses.length, 'buses');
    },

    // ============================================
    // DRAW ROUTE LINES (one per bus)
    // ============================================
    drawRoutes() {
        this.buses.forEach(bus => {
            if (!bus.stops || bus.stops.length < 2) return;
            const coords = bus.stops.map(s => [s.lat, s.lng]);
            const line = L.polyline(coords, {
                color: bus.color,
                weight: 4,
                opacity: 0.6,
                dashArray: '8, 6',
            }).addTo(this.map);
            line.bindTooltip(`${bus.name} Route`, {sticky: true});
            this.routeLines[bus.id] = line;
        });
    },

    // ============================================
    // DRAW STOP MARKERS (small circles)
    // ============================================
    drawStops() {
        this.buses.forEach(bus => {
            (bus.stops || []).forEach(stop => {
                const marker = L.circleMarker([stop.lat, stop.lng], {
                    radius: 5,
                    fillColor: bus.color,
                    color: 'white',
                    weight: 2,
                    fillOpacity: 0.9,
                }).addTo(this.map);
                marker.bindTooltip(`📍 ${stop.name}`, {direction: 'top'});
                this.stopMarkers.push(marker);
            });
        });
    },

    // ============================================
    // DRAW BUS MARKERS (custom icons)
    // ============================================
    drawBuses() {
        this.buses.forEach(bus => {
            // Use first stop coordinates if no current_lat
            const lat = bus.current_lat || (bus.stops[0] && bus.stops[0].lat);
            const lng = bus.current_lng || (bus.stops[0] && bus.stops[0].lng);
            if (!lat || !lng) return;

            const icon = this.createBusIcon(bus.color, bus.name);
            const marker = L.marker([lat, lng], {icon: icon}).addTo(this.map);
            marker.bindPopup(`
                <div style="font-family:sans-serif;text-align:center;">
                    <div style="background:${bus.color};color:white;padding:6px;border-radius:6px;font-weight:bold;">
                        🚌 ${bus.name}
                    </div>
                    <div style="font-size:0.85em;margin-top:6px;color:#374151;">
                        ${bus.route_description}
                    </div>
                    <div style="font-size:0.75em;margin-top:4px;color:#6B7280;">
                        Status: ${bus.status}
                    </div>
                </div>
            `);
            this.busMarkers[bus.id] = marker;
        });
    },

    // ============================================
    // CREATE CUSTOM BUS ICON (HTML/CSS based)
    // AUTHOR: Nahid Hassan + Grace
    // ============================================
    createBusIcon(color, name) {
        return L.divIcon({
            className: 'custom-bus-icon',
            html: `
                <div style="
                    background:${color};
                    color:white;
                    width:36px; height:36px;
                    border-radius:50%;
                    display:flex; align-items:center; justify-content:center;
                    font-size:18px;
                    border:3px solid white;
                    box-shadow:0 4px 12px rgba(0,0,0,0.4);
                    animation: busPulse 2s infinite;
                ">🚌</div>
            `,
            iconSize: [36, 36],
            iconAnchor: [18, 18],
        });
    },

    // ============================================
    // DRAW MAP LEGEND
    // AUTHOR: Nahid Hassan
    // ============================================
    drawLegend() {
        const legend = document.getElementById('map-legend');
        legend.innerHTML = `
            <div style="font-weight:bold;margin-bottom:6px;color:#1E40AF;">🚌 Buses</div>
            ${this.buses.map(b => `
                <div class="legend-item">
                    <div class="legend-dot" style="background:${b.color};"></div>
                    <span>${b.name}</span>
                </div>
            `).join('')}
        `;
    },

    // ============================================
    // SIMULATION MODE - Animate buses along routes
    // AUTHOR: Grace Pranto Bairagee
    // ============================================
    startSimulation() {
        this.stopRealtime();
        this.stopSimulation();

        // Initialize simulation state for each bus
        this.buses.forEach(bus => {
            if (!bus.stops || bus.stops.length < 2) return;
            this.simulationState[bus.id] = {
                stopIndex: 0,       // Current stop they're heading FROM
                progress: 0,        // 0 to 1, how far between stops
                pauseTimer: 0,      // Pause at each stop
            };
        });

        // Animation loop - runs every 100ms
        this.simulationInterval = setInterval(() => {
            this.tickSimulation();
        }, 100);

        document.getElementById('map-mode-info').innerHTML =
            '🎬 <strong>Simulation Mode:</strong> Buses move automatically along routes (5 sec per segment, 3 sec pause at stops)';
    },

    tickSimulation() {
        const SEGMENT_DURATION = 5000;  // 5 seconds per stop-to-stop
        const PAUSE_DURATION = 3000;    // 3 seconds pause at each stop
        const TICK = 100;

        this.buses.forEach(bus => {
            const state = this.simulationState[bus.id];
            if (!state || !bus.stops || bus.stops.length < 2) return;

            // Pause logic
            if (state.pauseTimer > 0) {
                state.pauseTimer -= TICK;
                return;
            }

            // Advance progress
            state.progress += TICK / SEGMENT_DURATION;

            // Reached next stop?
            if (state.progress >= 1) {
                state.progress = 0;
                state.stopIndex++;

                // Loop back to start when reaching the end
                if (state.stopIndex >= bus.stops.length - 1) {
                    state.stopIndex = 0;
                }

                // Pause at stop
                state.pauseTimer = PAUSE_DURATION;
            }

            // Calculate current position (linear interpolation)
            const fromStop = bus.stops[state.stopIndex];
            const toStop = bus.stops[state.stopIndex + 1];
            if (!fromStop || !toStop) return;

            const lat = fromStop.lat + (toStop.lat - fromStop.lat) * state.progress;
            const lng = fromStop.lng + (toStop.lng - fromStop.lng) * state.progress;

            // Update marker position
            const marker = this.busMarkers[bus.id];
            if (marker) {
                marker.setLatLng([lat, lng]);
            }
        });
    },

    stopSimulation() {
        if (this.simulationInterval) {
            clearInterval(this.simulationInterval);
            this.simulationInterval = null;
        }
    },

    // ============================================
    // REAL-TIME MODE - Poll GPS every 3 seconds
    // AUTHOR: Grace Pranto Bairagee
    // (Actual logic in map_realtime.js)
    // ============================================
    startRealtime() {
        this.stopSimulation();
        this.stopRealtime();

        if (typeof RealtimeTracker !== 'undefined') {
            RealtimeTracker.start(this.busMarkers, (info) => {
                document.getElementById('map-mode-info').innerHTML = info;
            });
        }
    },

    stopRealtime() {
        if (typeof RealtimeTracker !== 'undefined') {
            RealtimeTracker.stop();
        }
    },

    // ============================================
    // TAB SWITCHING
    // ============================================
    switchTab(tab) {
        this.currentTab = tab;
        document.querySelectorAll('.map-tab').forEach(t => {
            t.classList.toggle('active', t.dataset.tab === tab);
        });

        if (tab === 'simulation') {
            this.startSimulation();
        } else {
            this.startRealtime();
        }
    },

    // ============================================
    // CLEANUP (when leaving map section)
    // AUTHOR: Afroza Hoque Rimu - Memory leak prevention
    // ============================================
    cleanup() {
        this.stopSimulation();
        this.stopRealtime();
        if (this.map) {
            this.map.remove();
            this.map = null;
        }
        this.busMarkers = {};
        this.routeLines = {};
        this.stopMarkers = [];
        this.simulationState = {};
    },
};

// Add CSS animation for bus markers (injected once)
if (!document.getElementById('bus-icon-style')) {
    const style = document.createElement('style');
    style.id = 'bus-icon-style';
    style.textContent = `
        @keyframes busPulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.1); }
        }
        .custom-bus-icon { background: transparent !important; border: none !important; }
    `;
    document.head.appendChild(style);
}

window.MapManager = MapManager;
console.log('[QA-LOG] map_simulation.js loaded');
