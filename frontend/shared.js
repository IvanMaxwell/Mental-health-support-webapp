// Shared API Utilities for SERENOVA
const API_BASE = 'http://127.0.0.1:8000/api';

const auth = {
    getToken() { return localStorage.getItem('access_token'); },
    getRefreshToken() { return localStorage.getItem('refresh_token'); },
    setToken(token) { localStorage.setItem('access_token', token); },
    setRefreshToken(token) { localStorage.setItem('refresh_token', token); },

    logout() {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = 'landing.html';
    },

    /**
     * Make an authenticated API request.
     * FIX: No longer returns undefined on 401 — instead returns a synthetic
     * error Response so callers don't get a null-pointer crash.
     */
    async request(path, options = {}) {
        const token = this.getToken();
        const headers = {
            'Content-Type': 'application/json',
            ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
            ...options.headers
        };

        let response;
        try {
            response = await fetch(`${API_BASE}${path}`, { ...options, headers });
        } catch (networkError) {
            console.error('Network error:', networkError);
            // Return a synthetic failed response so callers can handle gracefully
            return new Response(JSON.stringify({ success: false, error: { code: 'NETWORK_ERROR', message: 'Cannot reach server.' } }), {
                status: 503,
                headers: { 'Content-Type': 'application/json' }
            });
        }

        // Handle 401 — token expired or invalid
        if (response.status === 401 && !path.includes('/auth/')) {
            // Attempt silent token refresh
            const refreshed = await this.tryRefresh();
            if (refreshed) {
                // Retry original request with new token
                headers['Authorization'] = `Bearer ${this.getToken()}`;
                try {
                    return await fetch(`${API_BASE}${path}`, { ...options, headers });
                } catch {
                    this.logout();
                    return null;
                }
            } else {
                this.logout();
                return null; // Caller must check for null after logout redirect
            }
        }

        return response;
    },

    /**
     * Try to refresh the access token silently.
     * Returns true on success, false on failure.
     */
    async tryRefresh() {
        const refresh = this.getRefreshToken();
        if (!refresh) return false;
        try {
            const res = await fetch(`${API_BASE}/auth/token/refresh/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ refresh })
            });
            if (res.ok) {
                const data = await res.json();
                if (data.access) {
                    this.setToken(data.access);
                    return true;
                }
            }
        } catch { /* silent */ }
        return false;
    },

    checkAuth() {
        const publicPages = ['landing.html', 'login.html', 'signup.html'];
        const isPublic = publicPages.some(page => window.location.pathname.includes(page));
        const hasToken = !!this.getToken();

        if (!hasToken && !isPublic) {
            window.location.href = 'landing.html';
        } else if (hasToken && isPublic && !window.location.pathname.includes('landing.html')) {
            window.location.href = 'home.html';
        }
    }
};

// ================================================================
// Global Navigation Component
// ================================================================
function renderNav() {
    const hasToken = !!auth.getToken();
    const nav = document.createElement('nav');
    nav.setAttribute('role', 'navigation');
    nav.setAttribute('aria-label', 'Main navigation');
    nav.innerHTML = `
        <a href="landing.html" class="brand">SERENOVA</a>
        <div class="links">
            ${hasToken ? `
                <a href="home.html">Home</a>
                <a href="dashboard.html">Dashboard</a>
                <a href="chat.html">Chat</a>
                <a href="mood.html">Mood</a>
                <a href="activity.html">Activities</a>
                <a href="journal.html">Journal</a>
                <a href="analyze.html">Analytics</a>
                <a href="graph.html">Graph</a>
                <a href="photos.html">Photos</a>
                <a href="#" id="logout-link">Logout</a>
            ` : `
                <a href="login.html">Login</a>
                <a href="signup.html">Sign Up</a>
            `}
        </div>
    `;
    document.body.prepend(nav);

    // Wire logout safely (avoid inline onclick in innerHTML)
    const logoutLink = nav.querySelector('#logout-link');
    if (logoutLink) {
        logoutLink.addEventListener('click', (e) => {
            e.preventDefault();
            auth.logout();
        });
    }
}

// ================================================================
// Initialize on every page load
// ================================================================
document.addEventListener('DOMContentLoaded', () => {
    auth.checkAuth();
    if (!document.querySelector('nav')) {
        renderNav();
    }
});
