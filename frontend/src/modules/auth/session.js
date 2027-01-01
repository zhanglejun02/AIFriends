const ACCESS_KEY = 'aifriends_access'
const REFRESH_KEY = 'aifriends_refresh'

export function getAccessToken() {
  return localStorage.getItem(ACCESS_KEY) || ''
}

export function isLoggedIn() {
  return Boolean(getAccessToken())
}

export function saveTokens(payload) {
  if (payload?.access) localStorage.setItem(ACCESS_KEY, payload.access)
  if (payload?.refresh) localStorage.setItem(REFRESH_KEY, payload.refresh)
}

export function clearTokens() {
  localStorage.removeItem(ACCESS_KEY)
  localStorage.removeItem(REFRESH_KEY)
}

export function authHeaders(extra = {}) {
  const headers = { ...extra }
  const token = getAccessToken()
  if (token) headers.Authorization = `Bearer ${token}`
  return headers
}

export async function apiFetch(url, options = {}) {
  const headers = authHeaders(options.headers || {})
  if (options.body && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json'
  }
  const response = await fetch(url, { ...options, headers })
  if (response.status === 401 && localStorage.getItem(REFRESH_KEY)) {
    const refreshed = await fetch('/api/token/refresh/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh: localStorage.getItem(REFRESH_KEY) }),
    })
    if (refreshed.ok) {
      const data = await refreshed.json()
      saveTokens(data)
      const retryHeaders = authHeaders(options.headers || {})
      if (options.body && !retryHeaders['Content-Type']) {
        retryHeaders['Content-Type'] = 'application/json'
      }
      return fetch(url, { ...options, headers: retryHeaders })
    }
    clearTokens()
  }
  return response
}
