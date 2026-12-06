/*
============================================
FILE: static/js/app.js
PURPOSE: Main SPA logic for BUBT Bus Portal
AUTHOR: Nahid Hassan (ID: 20234103211) - Frontend Developer (UI/UX)
CONTRIBUTORS:
  - Maksura Jahan Likhon (ID: 20324103254) - API integration & auth flow
  - Ashik Roy (ID: 20234103268) - Data rendering helpers
  - Afroza Hoque Rimu (ID: 20234103239) - Form validation hooks & error handling
  - Grace Pranto Bairagee (ID: 20234103237) - Map section triggers
============================================
*/

// ============================================
// GLOBAL STATE & CONFIG
// AUTHOR: Nahid Hassan
// ============================================
const App = {
    currentUser: null,
    buses: [],
    currentSection: null,
};

// ============================================
// API HELPER (centralized fetch wrapper)
// AUTHOR: Maksura Jahan Likhon
// CONTRIBUTOR: Afroza Hoque Rimu - Error handling
// ============================================
async function apiCall(endpoint, options = {}) {
    try {
        const defaults = {
            headers: {'Content-Type': 'application/json'},
            credentials: 'same-origin',
        };
        const config = {...defaults, ...options};
        if (config.body && typeof config.body !== 'string') {
            config.body = JSON.stringify(config.body);
        }
        const response = await fetch(endpoint, config);
        const data = await response.json();
        return {ok: response.ok, status: response.status, data};
    } catch (err) {
        console.error('[API ERROR]', endpoint, err);
        Toast.error('Network error. Please check your connection.');
        return {ok: false, status: 0, data: {success: false, message: 'Network error'}};
    }
}

// ============================================
// INITIALIZATION (runs after page load)
// AUTHOR: Nahid Hassan
// ============================================
document.addEventListener('DOMContentLoaded', () => {
    console.log('[QA-LOG] App initializing...');
    
    // Show loader for 3 seconds, then transition to app
    setTimeout(() => {
        const loader = document.getElementById('loader-screen');
        const app = document.getElementById('app');
        loader.classList.add('fade-out');
        setTimeout(() => {
            loader.classList.add('hidden');
            app.classList.remove('hidden');
            App.checkSession();
        }, 600);
    }, 3000);
});

// ============================================
// SESSION CHECK (auto-login if session exists)
// AUTHOR: Maksura Jahan Likhon
// ============================================
App.checkSession = async function() {
    const res = await apiCall('/api/auth/session/');
    if (res.ok && res.data.data.authenticated) {
        App.currentUser = res.data.data;
        App.enterApp();
    } else {
        App.showAuthScreen();
    }
};

App.showAuthScreen = function() {
    document.getElementById('top-header').classList.add('hidden');
    App.hideAllSections();
    document.getElementById('auth-section').classList.remove('hidden');
};

// ============================================
// AUTH TAB SWITCHING
// AUTHOR: Nahid Hassan
// ============================================
App.switchAuthTab = function(tab) {
    document.querySelectorAll('.auth-tab').forEach(t => {
        t.classList.toggle('active', t.dataset.tab === tab);
    });
    document.getElementById('login-form').classList.toggle('hidden', tab !== 'login');
    document.getElementById('register-form').classList.toggle('hidden', tab !== 'register');
};

// ============================================
// LOGIN HANDLER
// AUTHOR: Maksura Jahan Likhon
// CONTRIBUTOR: Afroza Hoque Rimu - Validation
// ============================================
App.handleLogin = async function(event) {
    event.preventDefault();
    const uid = document.getElementById('login-uid').value;
    const pw = document.getElementById('login-pw').value;
    
    // ----- Rimu's validation -----
    const idCheck = Validator.isValidUniversityId(uid);
    if (!idCheck.valid) { Toast.error(idCheck.msg); return; }
    const pwCheck = Validator.isValidPassword(pw);
    if (!pwCheck.valid) { Toast.error(pwCheck.msg); return; }
    
    Toast.info('Signing in...');
    const res = await apiCall('/api/auth/login/', {
        method: 'POST',
        body: {university_id: idCheck.value, password: pw},
    });
    
    if (res.ok && res.data.success) {
        Toast.success(`Welcome, ${res.data.data.full_name || res.data.data.university_id}!`);
        App.currentUser = res.data.data;
        setTimeout(() => App.enterApp(), 600);
    } else {
        Toast.error(res.data.message || 'Login failed');
    }
};

// ============================================
// REGISTER HANDLER
// AUTHOR: Maksura Jahan Likhon
// CONTRIBUTOR: Afroza Hoque Rimu - Validation
// ============================================
App.handleRegister = async function(event) {
    event.preventDefault();
    const uid = document.getElementById('reg-uid').value;
    const role = document.getElementById('reg-role').value;
    const name = document.getElementById('reg-name').value;
    const email = document.getElementById('reg-email').value;
    const phone = document.getElementById('reg-phone').value;
    const pw = document.getElementById('reg-pw').value;
    const pw2 = document.getElementById('reg-pw2').value;
    
    // ----- Rimu's validation chain -----
    const idCheck = Validator.isValidUniversityId(uid);
    if (!idCheck.valid) { Toast.error(idCheck.msg); return; }
    const emailCheck = Validator.isValidEmail(email);
    if (!emailCheck.valid) { Toast.error(emailCheck.msg); return; }
    const pwCheck = Validator.isValidPassword(pw);
    if (!pwCheck.valid) { Toast.error(pwCheck.msg); return; }
    const matchCheck = Validator.passwordsMatch(pw, pw2);
    if (!matchCheck.valid) { Toast.error(matchCheck.msg); return; }
    if (!name.trim()) { Toast.error('Name is required'); return; }
    
    Toast.info('Creating account...');
    const res = await apiCall('/api/auth/register/', {
        method: 'POST',
        body: {
            university_id: idCheck.value, password: pw, password_confirm: pw2,
            email: emailCheck.value, full_name: name.trim(),
            phone: phone.trim(), role: role,
        },
    });
    
    if (res.ok && res.data.success) {
        Toast.success(`Account created! Welcome, ${name}!`);
        App.currentUser = res.data.data;
        setTimeout(() => App.enterApp(), 600);
    } else {
        Toast.error(res.data.message || 'Registration failed');
    }
};

// ============================================
// LOGOUT HANDLER
// AUTHOR: Maksura Jahan Likhon
// ============================================
App.logout = async function() {
    if (!confirm('Are you sure you want to logout?')) return;
    await apiCall('/api/auth/logout/', {method: 'POST'});
    App.currentUser = null;
    Toast.success('Logged out successfully');
    setTimeout(() => location.reload(), 600);
};

// ============================================
// ENTER APP (after successful auth)
// AUTHOR: Nahid Hassan
// ============================================
App.enterApp = function() {
    document.getElementById('auth-section').classList.add('hidden');
    document.getElementById('top-header').classList.remove('hidden');
    document.getElementById('header-user-info').textContent =
        `${App.currentUser.full_name || App.currentUser.university_id} (${App.currentUser.role})`;
    App.goHome();
};

// ============================================
// NAVIGATION HELPERS
// AUTHOR: Nahid Hassan
// ============================================
App.hideAllSections = function() {
    document.querySelectorAll('.section').forEach(s => s.classList.add('hidden'));
};

App.goHome = function() {
    App.hideAllSections();
    if (App.currentUser.role === 'admin') {
        document.getElementById('admin-dashboard').classList.remove('hidden');
        document.getElementById('admin-name').textContent =
            App.currentUser.full_name || App.currentUser.university_id;
    } else {
        document.getElementById('student-dashboard').classList.remove('hidden');
        document.getElementById('student-name').textContent =
            App.currentUser.full_name || App.currentUser.university_id;
    }
    App.currentSection = 'home';
};

App.showSection = function(sectionId) {
    App.hideAllSections();
    const section = document.getElementById(sectionId);
    if (!section) { Toast.error('Section not found'); return; }
    section.classList.remove('hidden');
    App.currentSection = sectionId;
    
    // Trigger section-specific data loading
    switch(sectionId) {
        case 'schedule-section': App.loadSchedules(); break;
        case 'notice-section': App.loadNotices(); break;
        case 'complaint-section': App.loadComplaintForm(); break;
        case 'schedule-admin-section': App.loadScheduleAdmin(); break;
        case 'notice-admin-section': App.loadNoticeAdmin(); break;
        case 'complaint-admin-section': App.loadComplaintsAdmin(); break;
        case 'map-section': App.initMap(); break;
    }
};

// ============================================
// SCHEDULE LOADER (Student view)
// AUTHOR: Ashik Roy - Data rendering
// CONTRIBUTOR: Nahid Hassan - UI cards
// ============================================
App.loadSchedules = async function() {
    const container = document.getElementById('schedule-list');
    container.innerHTML = '<p class="loading-msg">Loading schedules...</p>';
    
    const res = await apiCall('/api/schedules/');
    if (!res.ok || !res.data.success) {
        container.innerHTML = '<p class="loading-msg">Failed to load schedules</p>';
        return;
    }
    
    const schedules = res.data.data.schedules;
    if (schedules.length === 0) {
        container.innerHTML = '<p class="loading-msg">No schedules available</p>';
        return;
    }
    
    container.innerHTML = schedules.map(s => `
        <div class="schedule-card" style="border-left-color:${s.color}">
            <div class="schedule-bus-name">🚌 ${s.bus_name}</div>
            <div class="schedule-route">${s.route}</div>
            <div class="schedule-trips">
                ${s.trips.map(t => `
                    <span class="trip-chip ${t.direction === 'to_campus' ? 'to-campus' : 'from-campus'}">
                        ${t.time} ${t.direction === 'to_campus' ? '→ Campus' : '← Campus'}
                    </span>
                `).join('')}
            </div>
        </div>
    `).join('');
};

// ============================================
// NOTICE LOADER (Student view)
// AUTHOR: Ashik Roy
// CONTRIBUTOR: Nahid Hassan - UI cards
// ============================================
App.loadNotices = async function() {
    const container = document.getElementById('notice-list');
    container.innerHTML = '<p class="loading-msg">Loading notices...</p>';
    
    const res = await apiCall('/api/notices/');
    if (!res.ok || !res.data.success) {
        container.innerHTML = '<p class="loading-msg">Failed to load notices</p>';
        return;
    }
    
    const notices = res.data.data.notices;
    if (notices.length === 0) {
        container.innerHTML = '<p class="loading-msg">No notices yet</p>';
        return;
    }
    
    container.innerHTML = notices.map(n => `
        <div class="notice-card priority-${n.priority}">
            <div class="notice-title">
                ${escapeHtml(n.title)}
                <span class="priority-badge ${n.priority}">${n.priority_display}</span>
            </div>
            <div class="notice-meta">
                Posted by ${escapeHtml(n.posted_by)} • ${n.time_ago}
            </div>
            <div class="notice-content">${escapeHtml(n.content)}</div>
        </div>
    `).join('');
};

// ============================================
// COMPLAINT FORM LOADER (Student)
// AUTHOR: Maksura Jahan Likhon
// CONTRIBUTOR: Ashik Roy - Bus dropdown population
// ============================================
App.loadComplaintForm = async function() {
    // Populate bus dropdown
    if (App.buses.length === 0) await App.loadBuses();
    const select = document.getElementById('complaint-bus');
    select.innerHTML = '<option value="">-- Not specific to a bus --</option>' +
        App.buses.map(b => `<option value="${b.id}">${b.name}</option>`).join('');
    
    // Load user's previous complaints
    App.loadMyComplaints();
};

App.loadMyComplaints = async function() {
    const container = document.getElementById('my-complaints-list');
    container.innerHTML = '<p class="loading-msg">Loading...</p>';
    
    const res = await apiCall('/api/complaints/');
    if (!res.ok) { container.innerHTML = '<p class="loading-msg">Failed to load</p>'; return; }
    
    const complaints = res.data.data.complaints;
    if (complaints.length === 0) {
        container.innerHTML = '<p class="loading-msg">No complaints yet</p>';
        return;
    }
    
    container.innerHTML = complaints.map(c => `
        <div class="complaint-card">
            <div class="complaint-subject">${escapeHtml(c.subject)}</div>
            <div class="complaint-meta">
                ${c.related_bus ? `🚌 ${escapeHtml(c.related_bus)} • ` : ''}${c.time_ago}
                <span class="status-badge status-${c.status}">${c.status_display}</span>
            </div>
            <div class="complaint-message">${escapeHtml(c.message)}</div>
        </div>
    `).join('');
};

App.handleComplaintSubmit = async function(event) {
    event.preventDefault();
    const subject = document.getElementById('complaint-subject').value;
    const message = document.getElementById('complaint-message').value;
    const busId = document.getElementById('complaint-bus').value;
    
    // ----- Rimu's validation -----
    const subjCheck = Validator.isValidSubject(subject);
    if (!subjCheck.valid) { Toast.error(subjCheck.msg); return; }
    const msgCheck = Validator.isValidMessage(message);
    if (!msgCheck.valid) { Toast.error(msgCheck.msg); return; }
    
    const res = await apiCall('/api/complaints/submit/', {
        method: 'POST',
        body: {
            subject: Validator.sanitize(subject),
            message: Validator.sanitize(message),
            bus_id: busId || null,
        },
    });
    
    if (res.ok && res.data.success) {
        Toast.success('Complaint submitted successfully!');
        document.getElementById('complaint-subject').value = '';
        document.getElementById('complaint-message').value = '';
        document.getElementById('complaint-bus').value = '';
        App.loadMyComplaints();
    } else {
        Toast.error(res.data.message || 'Failed to submit');
    }
};

// ============================================
// BUS DATA LOADER (used by multiple sections)
// AUTHOR: Ashik Roy
// ============================================
App.loadBuses = async function() {
    const res = await apiCall('/api/buses/');
    if (res.ok && res.data.success) {
        App.buses = res.data.data.buses;
    }
    return App.buses;
};

// ============================================
// ADMIN: SCHEDULE MANAGEMENT
// AUTHOR: Maksura Jahan Likhon
// ============================================
App.loadScheduleAdmin = async function() {
    if (App.buses.length === 0) await App.loadBuses();
    const busSelect = document.getElementById('sched-bus');
    busSelect.innerHTML = App.buses.map(b => `<option value="${b.id}">${b.name}</option>`).join('');
    
    const res = await apiCall('/api/schedules/');
    const container = document.getElementById('admin-schedule-list');
    if (!res.ok) { container.innerHTML = '<p class="loading-msg">Failed to load</p>'; return; }
    
    const schedules = res.data.data.schedules;
    container.innerHTML = schedules.map(s => `
        <div class="schedule-card" style="border-left-color:${s.color}">
            <div class="schedule-bus-name">🚌 ${s.bus_name}</div>
            <div class="schedule-route">${s.route}</div>
            <div class="schedule-trips">
                ${s.trips.map(t => `
                    <span class="trip-chip ${t.direction === 'to_campus' ? 'to-campus' : 'from-campus'}">
                        ${t.time} ${t.direction === 'to_campus' ? '→' : '←'}
                        <button class="btn-sm" style="background:transparent;border:none;cursor:pointer;color:#EF4444;margin-left:4px;"
                            onclick="App.deleteSchedule(${t.id})">×</button>
                    </span>
                `).join('')}
            </div>
        </div>
    `).join('');
};

App.handleScheduleAdd = async function(event) {
    event.preventDefault();
    const bus_id = document.getElementById('sched-bus').value;
    const departure_time = document.getElementById('sched-time').value;
    const direction = document.getElementById('sched-direction').value;
    
    if (!departure_time) { Toast.error('Please select a time'); return; }
    
    const res = await apiCall('/api/schedules/manage/', {
        method: 'POST',
        body: {bus_id: parseInt(bus_id), departure_time, direction},
    });
    
    if (res.ok && res.data.success) {
        Toast.success('Schedule added!');
        document.getElementById('sched-time').value = '';
        App.loadScheduleAdmin();
    } else {
        Toast.error(res.data.message || 'Failed to add');
    }
};

App.deleteSchedule = async function(id) {
    if (!confirm('Delete this schedule?')) return;
    const res = await apiCall(`/api/schedules/manage/${id}/`, {method: 'DELETE'});
    if (res.ok && res.data.success) {
        Toast.success('Schedule deleted');
        App.loadScheduleAdmin();
    } else {
        Toast.error('Failed to delete');
    }
};

// ============================================
// ADMIN: NOTICE MANAGEMENT
// AUTHOR: Maksura Jahan Likhon
// ============================================
App.loadNoticeAdmin = async function() {
    const res = await apiCall('/api/notices/');
    const container = document.getElementById('admin-notice-list');
    if (!res.ok) { container.innerHTML = '<p class="loading-msg">Failed to load</p>'; return; }
    
    const notices = res.data.data.notices;
    container.innerHTML = notices.map(n => `
        <div class="notice-card priority-${n.priority}">
            <div class="notice-title">
                ${escapeHtml(n.title)}
                <span class="priority-badge ${n.priority}">${n.priority_display}</span>
            </div>
            <div class="notice-meta">${n.time_ago}</div>
            <div class="notice-content">${escapeHtml(n.content)}</div>
            <div class="admin-actions">
                <button class="btn btn-danger btn-sm" onclick="App.deleteNotice(${n.id})">🗑️ Delete</button>
            </div>
        </div>
    `).join('');
};

App.handleNoticePost = async function(event) {
    event.preventDefault();
    const title = document.getElementById('notice-title').value;
    const content = document.getElementById('notice-content').value;
    const priority = document.getElementById('notice-priority').value;
    
    if (title.trim().length < 5) { Toast.error('Title too short (min 5 chars)'); return; }
    if (content.trim().length < 10) { Toast.error('Content too short (min 10 chars)'); return; }
    
    const res = await apiCall('/api/notices/create/', {
        method: 'POST',
        body: {
            title: Validator.sanitize(title),
            content: Validator.sanitize(content),
            priority,
        },
    });
    
    if (res.ok && res.data.success) {
        Toast.success('Notice published!');
        document.getElementById('notice-title').value = '';
        document.getElementById('notice-content').value = '';
        App.loadNoticeAdmin();
    } else {
        Toast.error(res.data.message || 'Failed to publish');
    }
};

App.deleteNotice = async function(id) {
    if (!confirm('Delete this notice?')) return;
    const res = await apiCall(`/api/notices/${id}/delete/`, {method: 'DELETE'});
    if (res.ok && res.data.success) {
        Toast.success('Notice deleted');
        App.loadNoticeAdmin();
    } else {
        Toast.error('Failed to delete');
    }
};

// ============================================
// ADMIN: COMPLAINT VIEWER
// AUTHOR: Maksura Jahan Likhon
// ============================================
App.loadComplaintsAdmin = async function() {
    const container = document.getElementById('admin-complaint-list');
    container.innerHTML = '<p class="loading-msg">Loading...</p>';
    
    const res = await apiCall('/api/complaints/');
    if (!res.ok) { container.innerHTML = '<p class="loading-msg">Failed to load</p>'; return; }
    
    const complaints = res.data.data.complaints;
    if (complaints.length === 0) {
        container.innerHTML = '<p class="loading-msg">No complaints yet</p>';
        return;
    }
    
    container.innerHTML = complaints.map(c => `
        <div class="complaint-card">
            <div class="complaint-subject">${escapeHtml(c.subject)}</div>
            <div class="complaint-meta">
                👤 ${escapeHtml(c.student_name)} (${c.student_id})
                ${c.related_bus ? ` • 🚌 ${escapeHtml(c.related_bus)}` : ''}
                • ${c.time_ago}
                <span class="status-badge status-${c.status}">${c.status_display}</span>
            </div>
            <div class="complaint-message">${escapeHtml(c.message)}</div>
            <div class="admin-actions">
                <button class="btn btn-sm btn-secondary" onclick="App.updateComplaintStatus(${c.id}, 'reviewing')">📋 Reviewing</button>
                <button class="btn btn-sm btn-primary" onclick="App.updateComplaintStatus(${c.id}, 'resolved')">✅ Resolve</button>
                <button class="btn btn-sm btn-danger" onclick="App.updateComplaintStatus(${c.id}, 'dismissed')">❌ Dismiss</button>
            </div>
        </div>
    `).join('');
};

App.updateComplaintStatus = async function(id, status) {
    const res = await apiCall(`/api/complaints/${id}/status/`, {
        method: 'POST',
        body: {status},
    });
    if (res.ok && res.data.success) {
        Toast.success(`Status updated to ${status}`);
        App.loadComplaintsAdmin();
    } else {
        Toast.error('Failed to update');
    }
};

// ============================================
// MAP INITIALIZATION (calls Grace's modules)
// AUTHOR: Nahid Hassan - Section trigger
// CONTRIBUTOR: Grace Pranto Bairagee - MapManager logic in separate files
// ============================================
App.initMap = async function() {
    if (App.buses.length === 0) await App.loadBuses();
    // MapManager is defined in map_simulation.js / map_realtime.js
    if (typeof MapManager !== 'undefined') {
        MapManager.init(App.buses);
    } else {
        document.getElementById('map').innerHTML =
            '<p style="text-align:center;padding:40px;">Map module loading...</p>';
    }
};
App.resetGPS = async function() {
    if (!confirm('Reset all buses to their starting positions?')) return;
    const res = await apiCall('/api/gps/reset/', {method: 'POST'});
    if (res.ok && res.data.success) {
        Toast.success(`Reset ${res.data.data.count} buses!`);
    } else {
        Toast.error('Failed to reset positions');
    }
};
// ============================================
// CREDITS MODAL
// AUTHOR: Nahid Hassan
// ============================================
App.showCredits = async function() {
    const modal = document.getElementById('credits-modal');
    const list = document.getElementById('credits-list');
    list.innerHTML = '<p class="loading-msg">Loading team...</p>';
    modal.classList.remove('hidden');
    
    const res = await apiCall('/api/credits/');
    if (res.ok && res.data.success) {
        const team = res.data.data.team;
        list.innerHTML = team.map(m => {
            const initials = m.name.split(' ').map(w => w[0]).slice(0, 2).join('').toUpperCase();
            return `
                <div class="credit-member">
                    <div class="credit-avatar">${initials}</div>
                    <div class="credit-info">
                        <div class="credit-name">${escapeHtml(m.name)}</div>
                        <div class="credit-id">ID: ${m.id}</div>
                        <div class="credit-role">${escapeHtml(m.role)}</div>
                    </div>
                </div>
            `;
        }).join('');
    }
};

App.hideCredits = function() {
    document.getElementById('credits-modal').classList.add('hidden');
};


// ============================================
// QR CODE DISPLAY FOR DRIVERS
// AUTHOR: Grace Pranto Bairagee - QR driver onboarding
// ============================================
App.showQRCodes = async function() {
    const modal = document.getElementById('qr-modal');
    const grid = document.getElementById('qr-grid');
    grid.innerHTML = '<p class="loading-msg">Loading QR codes...</p>';
    modal.classList.remove('hidden');
    
    // Load buses if not already
    if (App.buses.length === 0) await App.loadBuses();
    
    // Build QR URLs - use current host automatically
    const baseUrl = window.location.origin;
    
    grid.innerHTML = App.buses.map(bus => {
        const gpsUrl = `${baseUrl}/gps-sender/?bus=${bus.id}`;
        // Using api.qrserver.com - free QR generator, no account needed
        const qrImg = `https://api.qrserver.com/v1/create-qr-code/?size=180x180&data=${encodeURIComponent(gpsUrl)}`;
        return `
            <div style="background:white; padding:14px; border-radius:12px; text-align:center;
                        box-shadow:0 2px 8px rgba(0,0,0,0.1); border-top:5px solid ${bus.color};">
                <div style="font-weight:700; color:${bus.color}; font-size:1.1em; margin-bottom:8px;">
                    🚌 ${bus.name}
                </div>
                <img src="${qrImg}" alt="QR for ${bus.name}" 
                     style="width:100%; max-width:180px; height:auto; border-radius:6px;">
                <div style="font-size:0.72em; color:#6B7280; margin-top:8px; word-break:break-all;">
                    ${gpsUrl}
                </div>
            </div>
        `;
    }).join('');
};

App.hideQRCodes = function() {
    document.getElementById('qr-modal').classList.add('hidden');
};

// ============================================
// UTILITY: HTML escape (XSS prevention)
// AUTHOR: Afroza Hoque Rimu - Security
// ============================================
function escapeHtml(text) {
    if (text === null || text === undefined) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Make App globally accessible for inline onclick handlers
window.App = App;

console.log('[QA-LOG] app.js loaded successfully');
