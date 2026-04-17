/*
============================================
FILE: static/js/map_realtime.js
PURPOSE: Real-time GPS tracking module (polls server for live coordinates)
AUTHOR: Grace Pranto Bairagee (ID: 20234103237) - Real-time & Maps Specialist
CONTRIBUTORS:
  - Maksura Jahan Likhon (ID: 20324103254) - API integration
  - Afroza Hoque Rimu (ID: 20234103239) - Connection error handling
============================================
*/

// ============================================
// REALTIME TRACKER - Polls GPS data every 3 seconds
// AUTHOR: Grace Pranto Bairagee
// ============================================
const RealtimeTracker = {
    pollInterval: null,
    POLL_INTERVAL_MS: 3000,
    busMarkers: {},
    statusCallback: null,
    lastUpdateTimes: {},

    // ============================================
    // START POLLING
    // ============================================
    start(busMarkers, statusCallback) {
        this.busMarkers = busMarkers;
        this.statusCallback = statusCallback;
        this.stop();  // Clear any existing interval

        // Update status display
        this.updateStatus('📡 <strong>Real-Time Mode:</strong> Connecting to GPS...');

        // Immediate first poll
        this.poll();

        // Then poll every 3 seconds
        this.pollInterval = setInterval(() => this.poll(), this.POLL_INTERVAL_MS);
        console.log('[REALTIME] Tracking started');
    },

    // ============================================
    // POLL GPS ENDPOINT
    // AUTHOR: Maksura Jahan Likhon + Grace
    // ============================================
    async poll() {
        try {
            const response = await fetch('/api/gps/live/', {
                credentials: 'same-origin',
            });
            const result = await response.json();

            if (!result.success) {
                this.updateStatus('⚠️ <strong>Real-Time Mode:</strong> Server returned error');
                return;
            }

            const buses = result.data.buses;
            let activeCount = 0;
            let recentCount = 0;
            const now = new Date();

            buses.forEach(bus => {
                if (bus.lat == null || bus.lng == null) return;
                
                // Update marker position
                const marker = this.busMarkers[bus.id];
                if (marker) {
                    marker.setLatLng([bus.lat, bus.lng]);
                    activeCount++;

                    // Check if recently updated (within last 30 seconds)
                    if (bus.last_updated) {
                        const updatedAt = new Date(bus.last_updated);
                        const secondsAgo = (now - updatedAt) / 1000;
                        if (secondsAgo < 30) recentCount++;
                        this.lastUpdateTimes[bus.id] = secondsAgo;
                    }
                }
            });

            // Build status message
            const time = now.toLocaleTimeString();
            this.updateStatus(`
                📡 <strong>Real-Time Mode:</strong> ${activeCount} buses tracked
                • ${recentCount} active in last 30s
                • Last poll: ${time}
                <br><small style="opacity:0.7;">
                💡 To see live movement, open <a href="/gps-sender/" target="_blank" style="color:#1E40AF;">/gps-sender/</a>
                on a phone and start broadcasting.</small>
            `);

        } catch (err) {
            console.error('[REALTIME] Poll failed:', err);
            this.updateStatus('❌ <strong>Real-Time Mode:</strong> Connection error. Retrying...');
        }
    },

    // ============================================
    // STOP POLLING
    // ============================================
    stop() {
        if (this.pollInterval) {
            clearInterval(this.pollInterval);
            this.pollInterval = null;
            console.log('[REALTIME] Tracking stopped');
        }
    },

    // ============================================
    // UPDATE STATUS DISPLAY
    // ============================================
    updateStatus(html) {
        if (this.statusCallback) {
            this.statusCallback(html);
        }
    },
};

window.RealtimeTracker = RealtimeTracker;
console.log('[QA-LOG] map_realtime.js loaded');
