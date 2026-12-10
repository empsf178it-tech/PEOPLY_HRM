const PeoplyAPI = (() => {
  const isLocal = ['localhost', '127.0.0.1', ''].includes(window.location.hostname) || window.location.protocol === 'file:';
  const DEFAULT_BASE = isLocal
    ? 'http://127.0.0.1:8000/api/v1'
    : 'https://peoply-hrm-api.onrender.com/api/v1';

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
    localStorage.removeItem('peoply_user_ts');
    try {
      Object.keys(sessionStorage).forEach((k) => {
        if (k.startsWith('peoply_cache_')) sessionStorage.removeItem(k);
      });
    } catch {}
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

    let res;
    try {
      res = await fetch(`${getBaseUrl()}${endpoint}`, { ...options, headers });
    } catch (networkErr) {
      if (window.PeoplyDemoMock) {
        let bodyObj = {};
        if (typeof options.body === 'string') {
          bodyObj = JSON.parse(options.body || '{}');
        } else if (options.body instanceof FormData) {
          options.body.forEach((v, k) => {
            bodyObj[k] = v instanceof File ? v.name : v;
          });
        }
        return window.PeoplyDemoMock.handle(options.method || 'GET', endpoint, bodyObj);
      }
      throw networkErr;
    }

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

  const FAST_CACHE_PATHS = [
    '/departments/list/',
    '/departments/designations/',
    '/departments/shifts/',
    '/departments/holidays/',
    '/leaves/types/',
  ];

  async function cachedGet(ep) {
    const pathOnly = ep.split('?')[0];
    if (FAST_CACHE_PATHS.includes(pathOnly) && ep === pathOnly) {
      const key = `peoply_ref_${ep}`;
      try {
        const hit = JSON.parse(sessionStorage.getItem(key) || 'null');
        if (hit && Date.now() - hit.ts < 120000) {
          return hit.data;
        }
      } catch {}
      const fresh = await request(ep, { method: 'GET' });
      try { sessionStorage.setItem(key, JSON.stringify({ ts: Date.now(), data: fresh })); } catch {}
      return fresh;
    }
    return request(ep, { method: 'GET' });
  }

  return {
    getBaseUrl,
    getTokens,
    setTokens,
    clearAuth,
    get: cachedGet,
    async getWithCache(ep, onData) {
      const key = `peoply_cache_${ep}`;
      let rendered = false;
      try {
        const cached = sessionStorage.getItem(key);
        if (cached) {
          onData(JSON.parse(cached));
          rendered = true;
        }
      } catch {}
      const fresh = await request(ep, { method: 'GET' });
      try { sessionStorage.setItem(key, JSON.stringify(fresh)); } catch {}
      if (!rendered || JSON.stringify(fresh) !== sessionStorage.getItem(key + '_prev')) {
        onData(fresh);
      }
      try { sessionStorage.setItem(key + '_prev', JSON.stringify(fresh)); } catch {}
      return fresh;
    },
    post: (ep, body, opts = {}) =>
      request(ep, { method: 'POST', body: body instanceof FormData ? body : JSON.stringify(body), ...opts }),
    patch: (ep, body, opts = {}) =>
      request(ep, { method: 'PATCH', body: body instanceof FormData ? body : JSON.stringify(body), ...opts }),
    put: (ep, body, opts = {}) =>
      request(ep, { method: 'PUT', body: body instanceof FormData ? body : JSON.stringify(body), ...opts }),
    del: (ep) => request(ep, { method: 'DELETE' }),
    async download(ep, filename) {
      const res = await request(ep, { method: 'GET', rawResponse: true });
      let blob;
      let outName = filename;
      if (res && typeof res.blob === 'function') {
        blob = await res.blob();
      } else {
        const content = res?.content ?? JSON.stringify(res || {}, null, 2);
        const mimeType = res?.mimeType || 'text/plain;charset=utf-8';
        if (res?.filename) outName = res.filename;
        blob = new Blob([content], { type: mimeType });
      }
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = outName;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      if (res?._demoDownload && window.PeoplyUI) {
        PeoplyUI.toast(`Downloaded ${outName} (demo mode).`, 'success');
      }
    },
  };
})();

