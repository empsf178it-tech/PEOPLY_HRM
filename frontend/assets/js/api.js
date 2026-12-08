const PeoplyAPI = (() => {
  const DEFAULT_BASE = 'http://127.0.0.1:8000/api/v1';

  function getBaseUrl() {
    return localStorage.getItem('peoply_api_base') || DEFAULT_BASE;
  }

  function getTokens() {
    return {
      access: localStorage.getItem('peoply_access'),
      refresh: localStorage.getItem('peoply_refresh'),
    };
  }

  function setTokens(access, refresh) {
    if (access) localStorage.setItem('peoply_access', access);
    if (refresh) localStorage.setItem('peoply_refresh', refresh);
  }

  function clearAuth() {
    localStorage.removeItem('peoply_access');
    localStorage.removeItem('peoply_refresh');
    localStorage.removeItem('peoply_user');
  }

  async function refreshAccessToken() {
    const { refresh } = getTokens();
    if (!refresh) return false;
    try {
      const res = await fetch(`${getBaseUrl()}/auth/token/refresh/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh }),
      });
      if (!res.ok) return false;
      const data = await res.json();
      setTokens(data.access, data.refresh || refresh);
      return true;
    } catch {
      return false;
    }
  }

  async function request(endpoint, options = {}, _retried = false) {
    const { access } = getTokens();
    const isFormData = options.body instanceof FormData;
    const headers = { ...(options.headers || {}) };
    if (!isFormData && !headers['Content-Type']) {
      headers['Content-Type'] = 'application/json';
    }
    if (access && !options.skipAuth) {
      headers['Authorization'] = `Bearer ${access}`;
    }

    const res = await fetch(`${getBaseUrl()}${endpoint}`, { ...options, headers });

    if (res.status === 401 && !options.skipAuth && !_retried) {
      const refreshed = await refreshAccessToken();
      if (refreshed) {
        return request(endpoint, options, true);
      }
      clearAuth();
      if (!window.location.pathname.includes('/auth/')) {
        window.location.href = '../auth/login.html';
      }
      throw new Error('Session expired. Please sign in again.');
    }

    if (options.rawResponse) {
      if (!res.ok) throw new Error('Download failed.');
      return res;
    }

    const text = await res.text();
    const data = text ? JSON.parse(text) : {};
    if (!res.ok) {
      const msg = data.message || data.detail || (data.errors ? JSON.stringify(data.errors) : 'Request failed');
      throw new Error(msg);
    }
    return data;
  }

  return {
    getBaseUrl,
    getTokens,
    setTokens,
    clearAuth,
    get: (ep) => request(ep, { method: 'GET' }),
    post: (ep, body, opts = {}) =>
      request(ep, { method: 'POST', body: body instanceof FormData ? body : JSON.stringify(body), ...opts }),
    patch: (ep, body, opts = {}) =>
      request(ep, { method: 'PATCH', body: body instanceof FormData ? body : JSON.stringify(body), ...opts }),
    put: (ep, body, opts = {}) =>
      request(ep, { method: 'PUT', body: body instanceof FormData ? body : JSON.stringify(body), ...opts }),
    del: (ep) => request(ep, { method: 'DELETE' }),
    async download(ep, filename) {
      const res = await request(ep, { method: 'GET', rawResponse: true });
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    },
  };
})();

