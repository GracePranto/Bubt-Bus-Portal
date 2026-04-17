/*
============================================
FILE: static/js/validation.js
PURPOSE: Client-side form validation utilities
AUTHOR: Afroza Hoque Rimu (ID: 20234103239) - QA & System Integrator
============================================
Used by frontend forms to validate input before submission.
Reduces server load and gives instant user feedback.
*/

// ============================================
// VALIDATION FUNCTIONS
// AUTHOR: Afroza Hoque Rimu
// ============================================
const Validator = {
    
    // Validate university ID format
    isValidUniversityId(id) {
        if (!id) return { valid: false, msg: 'ID is required' };
        const cleaned = id.trim().toUpperCase();
        if (cleaned.length < 6) return { valid: false, msg: 'ID must be at least 6 characters' };
        if (cleaned.length > 15) return { valid: false, msg: 'ID cannot exceed 15 characters' };
        if (!/^[A-Z0-9]+$/.test(cleaned)) return { valid: false, msg: 'ID can only contain letters and numbers' };
        return { valid: true, value: cleaned };
    },
    
    // Validate password strength
    isValidPassword(pw) {
        if (!pw) return { valid: false, msg: 'Password is required' };
        if (pw.length < 6) return { valid: false, msg: 'Password must be at least 6 characters' };
        return { valid: true };
    },
    
    // Validate password match
    passwordsMatch(pw1, pw2) {
        if (pw1 !== pw2) return { valid: false, msg: 'Passwords do not match' };
        return { valid: true };
    },
    
    // Validate email format
    isValidEmail(email) {
        if (!email) return { valid: false, msg: 'Email is required' };
        const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!re.test(email)) return { valid: false, msg: 'Invalid email format' };
        return { valid: true, value: email.trim().toLowerCase() };
    },
    
    // Validate complaint subject
    isValidSubject(subj) {
        if (!subj || subj.trim().length < 5) {
            return { valid: false, msg: 'Subject must be at least 5 characters' };
        }
        return { valid: true };
    },
    
    // Validate complaint message
    isValidMessage(msg) {
        if (!msg || msg.trim().length < 10) {
            return { valid: false, msg: 'Message must be at least 10 characters' };
        }
        return { valid: true };
    },
    
    // Sanitize text input (remove HTML tags)
    sanitize(text) {
        if (!text) return '';
        return text.replace(/<[^>]*>/g, '').trim();
    },
};

// ============================================
// TOAST NOTIFICATION SYSTEM
// AUTHOR: Afroza Hoque Rimu - UX feedback
// ============================================
const Toast = {
    show(message, type = 'info', duration = 3000) {
        let container = document.getElementById('toast-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'toast-container';
            container.style.cssText = `position:fixed; top:20px; right:20px;
                z-index:9999; display:flex; flex-direction:column; gap:10px;`;
            document.body.appendChild(container);
        }
        
        const toast = document.createElement('div');
        const colors = {
            success: '#10B981', error: '#EF4444',
            warning: '#F59E0B', info: '#1E40AF',
        };
        toast.style.cssText = `background:${colors[type]}; color:white;
            padding:14px 20px; border-radius:8px; box-shadow:0 4px 12px rgba(0,0,0,0.2);
            font-family:Arial; min-width:250px; opacity:0;
            transform:translateX(100%); transition:all 0.3s;`;
        toast.textContent = message;
        container.appendChild(toast);
        
        setTimeout(() => {
            toast.style.opacity = '1';
            toast.style.transform = 'translateX(0)';
        }, 10);
        
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(100%)';
            setTimeout(() => toast.remove(), 300);
        }, duration);
    },
    
    success(msg) { this.show(msg, 'success'); },
    error(msg) { this.show(msg, 'error'); },
    warning(msg) { this.show(msg, 'warning'); },
    info(msg) { this.show(msg, 'info'); },
};

// Make available globally
window.Validator = Validator;
window.Toast = Toast;
