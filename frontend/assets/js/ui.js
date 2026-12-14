const PeoplyUI = (() => {
  function ensureToastContainer() {
    let c = document.getElementById('peoplyToastContainer');
    if (!c) {
      c = document.createElement('div');
      c.id = 'peoplyToastContainer';
      c.className = 'peoply-toast-container';
      document.body.appendChild(c);
    }
    return c;
  }

  function toast(message, type = 'success') {
    const container = ensureToastContainer();
    const el = document.createElement('div');
    el.className = `peoply-toast toast-${type} page-enter`;
    el.innerHTML = `<span>${escapeHtml(message)}</span><button type="button" class="btn-close btn-sm" aria-label="Close"></button>`;
    el.querySelector('.btn-close').onclick = () => el.remove();
    container.appendChild(el);
    setTimeout(() => el.remove(), 4200);
  }

  function escapeHtml(str) {
    if (str === null || str === undefined) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function formatCurrency(val) {
    const num = Number(val || 0);
    return new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(num);
  }

  function formatDate(iso) {
    if (!iso) return '—';
    const d = new Date(iso);
    if (isNaN(d.getTime())) return iso;
    return d.toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
  }

  function formatTime(iso) {
    if (!iso) return '—';
    const d = new Date(iso);
    if (isNaN(d.getTime())) return iso;
    return d.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' });
  }

  function statusBadge(status) {
    const s = String(status || '').toUpperCase();
    let cls = 'status-neutral';
    if (['ACTIVE', 'PRESENT', 'APPROVED', 'PAID', 'COMPLETED', 'SELECTED', 'OPEN', 'CONVERTED'].includes(s)) {
      cls = 'status-success';
    } else if (['LATE', 'HALF_DAY', 'PENDING', 'PENDING_MANAGER', 'PENDING_HR', 'ONBOARDING', 'IN_PROGRESS', 'INTERVIEW', 'SCREENING', 'ON_HOLD', 'DRAFT', 'PROCESSED'].includes(s)) {
      cls = 'status-warning';
    } else if (['ABSENT', 'REJECTED', 'TERMINATED', 'OFFBOARDED', 'CANCELLED', 'CLOSED'].includes(s)) {
      cls = 'status-danger';
    } else if (['ON_LEAVE', 'HOLIDAY', 'SCHEDULED', 'OFFERED'].includes(s)) {
      cls = 'status-info';
    }
    return `<span class="status-pill ${cls}">${escapeHtml(s.replace(/_/g, ' '))}</span>`;
  }

  function countUp(el, target, duration = 550) {
    if (!el) return;
    if (el._kpiRafId) cancelAnimationFrame(el._kpiRafId);
    el.dataset.kpiManaged = '1';
    const end = Number(target) || 0;
    const isFloat = !Number.isInteger(end);
    const start = performance.now();
    function step(now) {
      const p = Math.min(1, (now - start) / duration);
      const val = end * p;
      el.textContent = isFloat ? val.toFixed(1) : Math.round(val).toLocaleString('en-IN');
      if (p < 1) {
        el._kpiRafId = requestAnimationFrame(step);
      } else {
        el.textContent = isFloat ? end.toFixed(1) : end.toLocaleString('en-IN');
        delete el._kpiRafId;
      }
    }
    el._kpiRafId = requestAnimationFrame(step);
  }

  function initials(name) {
    return (name || 'U')
      .split(' ')
      .filter(Boolean)
      .slice(0, 2)
      .map((w) => w[0].toUpperCase())
      .join('');
  }

  function unwrapList(res) {
    return Array.isArray(res) ? res : (res.results || []);
  }

  // Auto-animate .kpi-value numbers when dashboards populate stats
  (function initAutoKpiCountUp() {
    if (typeof window === 'undefined' || !window.MutationObserver) return;
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    function animateKpiText(el, rawText) {
      if (el.hasAttribute('data-count') || el.dataset.kpiManaged === '1') return;
      const text = (rawText || '').trim();
      if (!text || el.dataset.kpiAnimating === '1' || el.dataset.kpiDone === text) return;
      const m = text.match(/^([^0-9-]*)(-?[\d,]+(?:\.\d+)?)(.*)$/);
      if (!m) return;
      const prefix = m[1];
      const numStr = m[2];
      const suffix = m[3];
      const target = parseFloat(numStr.replace(/,/g, ''));
      if (!isFinite(target) || target === 0) return;

      const decimals = (numStr.split('.')[1] || '').length;
      const hasCommas = numStr.includes(',');
      const duration = 420;
      const start = performance.now();
      el.dataset.kpiAnimating = '1';
      el.dataset.kpiDone = text;

      function tick(now) {
        const t = Math.min(1, (now - start) / duration);
        const eased = 1 - Math.pow(1 - t, 3);
        const current = target * eased;
        const formatted = decimals > 0
          ? current.toFixed(decimals)
          : (hasCommas ? Math.round(current).toLocaleString('en-IN') : String(Math.round(current)));
        el.textContent = `${prefix}${formatted}${suffix}`;
        if (t < 1) {
          requestAnimationFrame(tick);
        } else {
          el.textContent = text;
          delete el.dataset.kpiAnimating;
        }
      }
      requestAnimationFrame(tick);
    }

    function observeKpis() {
      document.querySelectorAll('.kpi-value').forEach((el) => {
        if (el.dataset.kpiObserved) return;
        el.dataset.kpiObserved = '1';
        animateKpiText(el, el.textContent);
        const obs = new MutationObserver(() => {
          if (el.dataset.kpiAnimating === '1') return;
          animateKpiText(el, el.textContent);
        });
        obs.observe(el, { childList: true, characterData: true, subtree: true });
      });
    }

    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', observeKpis);
    } else {
      observeKpis();
    }
  })();

  return { toast, escapeHtml, formatCurrency, formatDate, formatTime, statusBadge, countUp, initials, unwrapList };
})();

