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
    const end = Number(target) || 0;
    const isFloat = !Number.isInteger(end);
    const start = performance.now();
    function step(now) {
      const p = Math.min(1, (now - start) / duration);
      const val = end * p;
      el.textContent = isFloat ? val.toFixed(1) : Math.round(val).toLocaleString('en-IN');
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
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

  return { toast, escapeHtml, formatCurrency, formatDate, formatTime, statusBadge, countUp, initials, unwrapList };
})();

