/**
 * api.js — Shared API utility for LibraryOS frontend
 * Handles JWT auth, token refresh, and all endpoint calls
 */

const API_BASE = 'http://localhost:8000/api';

// ── Auth helpers ─────────────────────────────────────────────────────────────
function getToken()   { return localStorage.getItem('access'); }
function getUser()    { try { return JSON.parse(localStorage.getItem('user')); } catch { return null; } }
function logout()     { localStorage.clear(); window.location.href = 'index.html'; }
function requireAuth(allowedRoles = []) {
  const user = getUser();
  if (!user || !getToken()) { logout(); return null; }
  if (allowedRoles.length && !allowedRoles.includes(user.role)) {
    alert('Access denied for your role.');
    window.location.href = 'index.html';
    return null;
  }
  return user;
}

// ── Core fetch wrapper with JWT ──────────────────────────────────────────────
async function apiFetch(path, options = {}) {
  const headers = { 'Content-Type': 'application/json', ...options.headers };
  const token = getToken();
  if (token) headers['Authorization'] = `Bearer ${token}`;

  let res = await fetch(API_BASE + path, { ...options, headers });

  // Try token refresh on 401
  if (res.status === 401) {
    const refreshed = await refreshToken();
    if (refreshed) {
      headers['Authorization'] = `Bearer ${getToken()}`;
      res = await fetch(API_BASE + path, { ...options, headers });
    } else {
      logout();
      return null;
    }
  }
  if (!res.ok && res.status !== 204) {
    const err = await res.json().catch(() => ({}));
    throw new Error(JSON.stringify(err));
  }
  if (res.status === 204) return null;
  return res.json();
}

async function refreshToken() {
  const refresh = localStorage.getItem('refresh');
  if (!refresh) return false;
  try {
    const res = await fetch(`${API_BASE}/token/refresh/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh }),
    });
    if (res.ok) {
      const data = await res.json();
      localStorage.setItem('access', data.access);
      return true;
    }
  } catch { /* ignore */ }
  return false;
}

// ── API Methods ──────────────────────────────────────────────────────────────
const api = {
  // Dashboard
  stats:             () => apiFetch('/dashboard/stats/'),
  // Books
  books:             (q='') => apiFetch(`/books/${q}`),
  book:              (id)   => apiFetch(`/books/${id}/`),
  createBook:        (d)    => apiFetch('/books/', { method:'POST', body:JSON.stringify(d) }),
  updateBook:        (id,d) => apiFetch(`/books/${id}/`, { method:'PUT', body:JSON.stringify(d) }),
  deleteBook:        (id)   => apiFetch(`/books/${id}/`, { method:'DELETE' }),
  // Book Copies
  copies:            (q='') => apiFetch(`/book-copies/${q}`),
  createCopy:        (d)    => apiFetch('/book-copies/', { method:'POST', body:JSON.stringify(d) }),
  // Categories / Authors / Publishers
  categories:        ()     => apiFetch('/categories/'),
  createCategory:    (d)    => apiFetch('/categories/', { method:'POST', body:JSON.stringify(d) }),
  authors:           ()     => apiFetch('/authors/'),
  createAuthor:      (d)    => apiFetch('/authors/', { method:'POST', body:JSON.stringify(d) }),
  publishers:        ()     => apiFetch('/publishers/'),
  createPublisher:   (d)    => apiFetch('/publishers/', { method:'POST', body:JSON.stringify(d) }),
  // Members
  members:           (q='') => apiFetch(`/members/${q}`),
  member:            (id)   => apiFetch(`/members/${id}/`),
  createMember:      (d)    => apiFetch('/members/', { method:'POST', body:JSON.stringify(d) }),
  updateMember:      (id,d) => apiFetch(`/members/${id}/`, { method:'PUT', body:JSON.stringify(d) }),
  // Membership types
  membershipTypes:   ()     => apiFetch('/membership-types/'),
  // Staff
  staff:             ()     => apiFetch('/staff/'),
  createStaff:       (d)    => apiFetch('/staff/', { method:'POST', body:JSON.stringify(d) }),
  // Users
  users:             ()     => apiFetch('/users/'),
  createUser:        (d)    => apiFetch('/users/', { method:'POST', body:JSON.stringify(d) }),
  // Loans
  loans:             (q='') => apiFetch(`/loans/${q}`),
  createLoan:        (d)    => apiFetch('/loans/', { method:'POST', body:JSON.stringify(d) }),
  returnLoan:        (id)   => apiFetch(`/loans/${id}/return_book/`, { method:'PUT' }),
  markLate:          (id)   => apiFetch(`/loans/${id}/mark_late/`, { method:'PUT' }),
  myLoans:           ()     => apiFetch('/loans/my_loans/'),
  // Reservations
  reservations:      (q='') => apiFetch(`/reservations/${q}`),
  createReservation: (d)    => apiFetch('/reservations/', { method:'POST', body:JSON.stringify(d) }),
  cancelReservation: (id)   => apiFetch(`/reservations/${id}/cancel/`, { method:'PUT' }),
  fulfillReservation:(id)   => apiFetch(`/reservations/${id}/fulfill/`, { method:'PUT' }),
  myReservations:    ()     => apiFetch('/reservations/'),
  // Fines
  fines:             (q='') => apiFetch(`/fines/${q}`),
  payFine:           (id)   => apiFetch(`/fines/${id}/pay/`, { method:'PUT' }),
  myFines:           ()     => apiFetch('/fines/my_fines/'),
};

// ── UI Helpers ───────────────────────────────────────────────────────────────
function toast(msg, type = 'success') {
  const el = document.createElement('div');
  el.className = `toast toast-${type}`;
  el.textContent = msg;
  document.body.appendChild(el);
  requestAnimationFrame(() => el.classList.add('show'));
  setTimeout(() => { el.classList.remove('show'); setTimeout(() => el.remove(), 400); }, 3200);
}

function statusBadge(status) {
  const map = {
    available: 'badge-available', borrowed: 'badge-borrowed',
    returned:  'badge-returned',  late:     'badge-late',
    lost:      'badge-lost',      damaged:  'badge-damaged',
    active:    'badge-available', inactive: 'badge-late',
    pending:   'badge-borrowed',  fulfilled:'badge-returned',
    cancelled: 'badge-lost',      paid:     'badge-returned',
    unpaid:    'badge-late',      admin:    'badge-admin',
    staff:     'badge-staff',     member:   'badge-member',
  };
  return `<span class="badge ${map[status] || 'badge-default'}">${status}</span>`;
}

function formatDate(d) {
  if (!d) return '—';
  return new Date(d).toLocaleDateString('en-GB', { day:'2-digit', month:'short', year:'numeric' });
}

function escHtml(str) {
  const d = document.createElement('div');
  d.textContent = str ?? '';
  return d.innerHTML;
}

// Render user info in topbar
function renderTopbar() {
  const user = getUser();
  const el = document.getElementById('topbarUser');
  if (el && user) {
    el.innerHTML = `
      <span class="user-role-badge">${user.role}</span>
      <span class="user-name">${escHtml(user.username)}</span>
      <button class="btn-logout" onclick="logout()">Logout</button>
    `;
  }
}
