// Shared API Utilities
const API_BASE = 'http://127.0.0.1:8000/api';

const auth = {
    getToken() { return localStorage.getItem('access_token'); },
    setToken(token) { localStorage.setItem('access_token', token); },
    logout() {
        localStorage.removeItem('access_token');
        window.location.href = 'landing.html';
    },
    async request(path, options = {}) {
        const token = this.getToken();
        const headers = {
            'Content-Type': 'application/json',
            ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
            ...options.headers
        };

        const response = await fetch(`${API_BASE}${path}`, { ...options, headers });
        if (response.status === 401 && !path.includes('/auth/')) {
            this.logout();
            return;
        }
        return response;
    },
    checkAuth() {
        const publicPages = ['landing.html', 'login.html', 'signup.html'];
        const isPublic = publicPages.some(page => window.location.pathname.includes(page));
        const hasToken = !!this.getToken();

        if (!hasToken && !isPublic) {
            window.location.href = 'landing.html';
        } else if (hasToken && isPublic && !window.location.pathname.includes('landing.html')) {
            window.location.href = 'dashboard.html';
        }
    }
};

// Global Navigation Component
function renderNav() {
    const hasToken = !!auth.getToken();
    const nav = document.createElement('nav');
    nav.innerHTML = `
        <a href="landing.html" class="brand">SERENOVA</a>
        <div class="links">
            ${hasToken ? `
                <a href="dashboard.html">Dashboard</a>
                <a href="chat.html">Chat</a>
                <a href="mood.html">Mood</a>
                <a href="activity.html">Activities</a>
                <a href="wheel.html">Wheel</a>
                <a href="graph.html">Graph</a>
                <a href="photos.html">Photos</a>
                <a href="#" onclick="auth.logout()">Logout</a>
            ` : `
                <a href="login.html">Login</a>
                <a href="signup.html">Sign Up</a>
            `}
        </div>
    `;
    document.body.prepend(nav);
}

// Initialize on every page load
document.addEventListener('DOMContentLoaded', () => {
    auth.checkAuth();
    if (!document.querySelector('nav')) {
        renderNav();
    }
});
