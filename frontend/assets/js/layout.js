const PeoplyShell = (() => {
  const ROLE_MENUS = {
    SUPER_ADMIN: [
      { section: 'Overview', items: [
        { id: 'dashboard', label: 'Dashboard', icon: 'layout-dashboard', href: '../admin/dashboard.html' },
      ]},
      { section: 'Workforce', items: [
        { id: 'employees', label: 'Employees', icon: 'users', href: '../admin/employees.html' },
        { id: 'departments', label: 'Departments', icon: 'building-2', href: '../admin/departments.html' },
        { id: 'attendance', label: 'Attendance', icon: 'clock', href: '../admin/attendance.html' },
        { id: 'leaves', label: 'Leave Management', icon: 'calendar-off', href: '../admin/leaves.html' },
        { id: 'shifts', label: 'Shifts & Holidays', icon: 'calendar-days', href: '../admin/shifts-holidays.html' },
      ]},
      { section: 'Talent & Pay', items: [
        { id: 'payroll', label: 'Payroll', icon: 'wallet', href: '../admin/payroll.html' },
        { id: 'recruitment', label: 'Recruitment', icon: 'briefcase', href: '../admin/recruitment.html' },
        { id: 'performance', label: 'Performance', icon: 'trending-up', href: '../admin/performance.html' },
        { id: 'documents', label: 'Documents', icon: 'folder-open', href: '../admin/documents.html' },
      ]},
      { section: 'Insights & System', items: [
        { id: 'reports', label: 'Reports', icon: 'bar-chart-3', href: '../admin/reports.html' },
        { id: 'notifications', label: 'Notifications', icon: 'bell', href: '../admin/notifications.html' },
        { id: 'settings', label: 'Settings', icon: 'settings', href: '../admin/settings.html' },
      ]},
    ],
    HR_ADMIN: [
      { section: 'Overview', items: [
        { id: 'dashboard', label: 'Dashboard', icon: 'layout-dashboard', href: '../admin/dashboard.html' },
      ]},
      { section: 'Workforce', items: [
        { id: 'employees', label: 'Employees', icon: 'users', href: '../admin/employees.html' },
        { id: 'departments', label: 'Departments', icon: 'building-2', href: '../admin/departments.html' },
        { id: 'attendance', label: 'Attendance', icon: 'clock', href: '../admin/attendance.html' },
        { id: 'leaves', label: 'Leave Management', icon: 'calendar-off', href: '../admin/leaves.html' },
        { id: 'shifts', label: 'Shifts & Holidays', icon: 'calendar-days', href: '../admin/shifts-holidays.html' },
      ]},
      { section: 'Talent & Pay', items: [
        { id: 'payroll', label: 'Payroll', icon: 'wallet', href: '../admin/payroll.html' },
        { id: 'recruitment', label: 'Recruitment', icon: 'briefcase', href: '../admin/recruitment.html' },
        { id: 'performance', label: 'Performance', icon: 'trending-up', href: '../admin/performance.html' },
        { id: 'documents', label: 'Documents', icon: 'folder-open', href: '../admin/documents.html' },
      ]},
      { section: 'Insights', items: [
        { id: 'reports', label: 'Reports', icon: 'bar-chart-3', href: '../admin/reports.html' },
        { id: 'notifications', label: 'Notifications', icon: 'bell', href: '../admin/notifications.html' },
      ]},
    ],
    MANAGER: [
      { section: 'Manager Workspace', items: [
        { id: 'dashboard', label: 'Dashboard', icon: 'layout-dashboard', href: '../manager/dashboard.html' },
        { id: 'team', label: 'My Team', icon: 'users', href: '../manager/team.html' },
        { id: 'team-attendance', label: 'Team Attendance', icon: 'clock', href: '../manager/attendance.html' },
        { id: 'leave-approvals', label: 'Leave Approvals', icon: 'check-square', href: '../manager/leave-approvals.html' },
        { id: 'team-calendar', label: 'Team Calendar', icon: 'calendar', href: '../manager/team-calendar.html' },
        { id: 'performance', label: 'Performance', icon: 'trending-up', href: '../manager/performance.html' },
      ]},
      { section: 'Self Service', items: [
        { id: 'my-attendance', label: 'My Attendance', icon: 'fingerprint', href: '../employee/attendance.html' },
        { id: 'apply-leave', label: 'Apply Leave', icon: 'calendar-plus', href: '../employee/apply-leave.html' },
        { id: 'my-payslips', label: 'My Payslips', icon: 'file-text', href: '../employee/payslips.html' },
        { id: 'notifications', label: 'Notifications', icon: 'bell', href: '../employee/announcements.html' },
      ]},
    ],
    EMPLOYEE: [
      { section: 'My Workspace', items: [
        { id: 'dashboard', label: 'Dashboard', icon: 'layout-dashboard', href: '../employee/dashboard.html' },
        { id: 'profile', label: 'My Profile', icon: 'user', href: '../employee/profile.html' },
        { id: 'my-attendance', label: 'My Attendance', icon: 'clock', href: '../employee/attendance.html' },
        { id: 'apply-leave', label: 'Apply Leave', icon: 'calendar-plus', href: '../employee/apply-leave.html' },
        { id: 'leave-history', label: 'Leave History', icon: 'history', href: '../employee/leave-history.html' },
        { id: 'my-payslips', label: 'My Payslips', icon: 'wallet', href: '../employee/payslips.html' },
        { id: 'my-documents', label: 'My Documents', icon: 'folder-open', href: '../employee/documents.html' },
        { id: 'announcements', label: 'Announcements', icon: 'megaphone', href: '../employee/announcements.html' },
      ]},
    ],
  };

  function getDashboardHome(role) {
    if (role === 'SUPER_ADMIN' || role === 'HR_ADMIN') return '../admin/dashboard.html';
    if (role === 'MANAGER') return '../manager/dashboard.html';
    return '../employee/dashboard.html';
  }

  async function init({ pageTitle, breadcrumb, activeNav, allowedRoles, onSearch }) {
    if (!PeoplyAPI.getTokens().access) {
      window.location.href = '../auth/login.html';
      return null;
    }

    let user = null;
    try {
      const cached = localStorage.getItem('peoply_user');
      if (cached) user = JSON.parse(cached);
    } catch {}

    if (!user) {
      try {
        user = await PeoplyAPI.get('/auth/me/');
        localStorage.setItem('peoply_user', JSON.stringify(user));
        localStorage.setItem('peoply_user_ts', String(Date.now()));
      } catch {
        return null;
      }
    } else {
      const lastSync = Number(localStorage.getItem('peoply_user_ts') || 0);
      if (Date.now() - lastSync > 300000) {
        PeoplyAPI.get('/auth/me/')
          .then((fresh) => {
            localStorage.setItem('peoply_user', JSON.stringify(fresh));
            localStorage.setItem('peoply_user_ts', String(Date.now()));
          })
          .catch(() => {});
      }
    }

    const role = user.role_name || 'EMPLOYEE';
    if (allowedRoles && !allowedRoles.includes(role)) {
      window.location.href = getDashboardHome(role);
      return null;
    }

    if (user.theme_preference) {
      PeoplyTheme.apply(user.theme_preference);
    }

    const menuSections = ROLE_MENUS[role] || ROLE_MENUS.EMPLOYEE;
    const navHtml = menuSections
      .map(
        (sec) => `
        <div class="sidebar-section-title">${sec.section}</div>
        ${sec.items
          .map(
            (item) => `
          <a href="${item.href}" class="sidebar-link ${item.id === activeNav ? 'active' : ''}" title="${item.label}">
            <i data-lucide="${item.icon}"></i>
            <span class="nav-label">${item.label}</span>
          </a>`
          )
          .join('')}
      `
      )
      .join('');

    const sidebarEl = document.getElementById('peoplySidebar');
    if (sidebarEl) {
      sidebarEl.innerHTML = `
        <div class="sidebar-brand">
          <a href="${getDashboardHome(role)}" class="sidebar-brand-link">
            <div class="sidebar-brand-mark"><img src="../assets/images/peoply-mark.svg" alt="PEOPLY" width="24" height="24"></div>
            <div class="sidebar-brand-text">
              <span class="sidebar-brand-name">PEOPLY</span>
              <span class="sidebar-brand-tagline">People. Work. Growth.</span>
            </div>
          </a>
          <button class="btn btn-sm text-white-50 d-none d-lg-inline-flex p-1" id="sidebarCollapseBtn" title="Toggle sidebar">
            <i data-lucide="panel-left-close" style="width:16px;height:16px;"></i>
          </button>
        </div>
        <nav class="sidebar-nav">${navHtml}</nav>
      `;
    }

    const topbarEl = document.getElementById('peoplyTopbar');
    if (topbarEl) {
      const avatarContent = user.avatar_url
        ? `<img src="${user.avatar_url}" alt="${PeoplyUI.escapeHtml(user.full_name)}">`
        : PeoplyUI.initials(user.full_name);

      topbarEl.innerHTML = `
        <div class="topbar-left">
          <button class="icon-btn d-lg-none" id="mobileMenuBtn" title="Menu">
            <i data-lucide="menu"></i>
          </button>
          <div class="topbar-search">
            <i data-lucide="search" class="search-icon"></i>
            <input type="text" id="globalSearchInput" placeholder="Search modules... (Ctrl+K)" autocomplete="off">
            <div id="globalSearchResults" class="topbar-search-results d-none"></div>
          </div>
        </div>
        <div class="topbar-right">
          <button class="icon-btn" id="themeToggleBtn" title="Toggle Light/Dark Mode">
            <i data-lucide="${document.documentElement.getAttribute('data-theme') === 'dark' ? 'sun' : 'moon'}" id="themeToggleIcon"></i>
          </button>
          <div class="dropdown">
            <button class="icon-btn" data-bs-toggle="dropdown" aria-expanded="false" title="Notifications">
              <i data-lucide="bell"></i>
              <span class="notif-badge d-none" id="topbarNotifCount">0</span>
            </button>
            <div class="dropdown-menu dropdown-menu-end p-2" style="width:310px;">
              <div class="d-flex justify-content-between align-items-center px-2 py-1 border-bottom mb-1">
                <strong class="font-heading" style="font-size:13px;">Notifications</strong>
                <button class="btn btn-link btn-sm p-0 text-decoration-none" id="markAllReadBtn" style="font-size:12px;">Mark all read</button>
              </div>
              <div id="topbarNotifList" style="max-height:260px;overflow-y:auto;"></div>
            </div>
          </div>
          <div class="dropdown">
            <button class="btn btn-link text-decoration-none d-flex align-items-center gap-2 p-1" data-bs-toggle="dropdown" aria-expanded="false">
              <div class="avatar-circle">${avatarContent}</div>
              <div class="text-start d-none d-md-block">
                <div style="font-size:13px;font-weight:600;color:var(--text-primary);line-height:1.2;">${PeoplyUI.escapeHtml(user.full_name)}</div>
                <div style="font-size:11px;color:var(--text-muted);">${PeoplyUI.escapeHtml(user.role_display || role)}</div>
              </div>
              <i data-lucide="chevron-down" style="width:14px;height:14px;color:var(--text-muted);"></i>
            </button>
            <ul class="dropdown-menu dropdown-menu-end">
              <li><a class="dropdown-item" href="../employee/profile.html"><i data-lucide="user" class="me-2" style="width:14px;"></i>My Profile</a></li>
              <li><a class="dropdown-item" href="../auth/change-password.html"><i data-lucide="key" class="me-2" style="width:14px;"></i>Change Password</a></li>
              <li><hr class="dropdown-divider"></li>
              <li><button class="dropdown-item text-danger" id="logoutBtn"><i data-lucide="log-out" class="me-2" style="width:14px;"></i>Sign Out</button></li>
            </ul>
          </div>
        </div>
      `;
    }

    const titleEl = document.getElementById('pageTitle');
    const crumbEl = document.getElementById('pageBreadcrumb');
    if (titleEl && pageTitle) titleEl.textContent = pageTitle;
    if (crumbEl && breadcrumb) crumbEl.textContent = breadcrumb;

    // Wire events
    const collapseBtn = document.getElementById('sidebarCollapseBtn');
    if (collapseBtn && sidebarEl) {
      if (localStorage.getItem('peoply_sidebar_collapsed') === '1') {
        sidebarEl.classList.add('collapsed');
      }
      collapseBtn.onclick = () => {
        sidebarEl.classList.toggle('collapsed');
        localStorage.setItem('peoply_sidebar_collapsed', sidebarEl.classList.contains('collapsed') ? '1' : '0');
      };
    }

    const mobileBtn = document.getElementById('mobileMenuBtn');
    const backdrop = document.getElementById('sidebarBackdrop');
    if (mobileBtn && sidebarEl && backdrop) {
      mobileBtn.onclick = () => {
        sidebarEl.classList.add('mobile-open');
        backdrop.classList.add('show');
      };
      backdrop.onclick = () => {
        sidebarEl.classList.remove('mobile-open');
        backdrop.classList.remove('show');
      };
    }

    const themeBtn = document.getElementById('themeToggleBtn');
    if (themeBtn) themeBtn.onclick = () => PeoplyTheme.toggle();

    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
      logoutBtn.onclick = async () => {
        try {
          await PeoplyAPI.post('/auth/logout/', { refresh: PeoplyAPI.getTokens().refresh });
        } catch {}
        PeoplyAPI.clearAuth();
        window.location.href = '../auth/login.html';
      };
    }

    const searchInput = document.getElementById('globalSearchInput');
    const searchResults = document.getElementById('globalSearchResults');
    if (searchInput) {
      if (onSearch) {
        searchInput.placeholder = 'Filter this page... (Ctrl+K)';
        searchInput.addEventListener('input', (e) => onSearch(e.target.value));
      } else if (searchResults) {
        const navItems = menuSections.flatMap((sec) =>
          sec.items.map((it) => ({ label: it.label, section: sec.section, href: it.href }))
        );
        const renderQuickResults = (q) => {
          const term = q.trim().toLowerCase();
          if (!term) {
            searchResults.classList.add('d-none');
            return;
          }
          const matches = navItems.filter(
            (it) => it.label.toLowerCase().includes(term) || it.section.toLowerCase().includes(term)
          );
          searchResults.innerHTML = matches.length
            ? matches
                .slice(0, 7)
                .map(
                  (m) => `
                  <a href="${m.href}" class="topbar-search-item">
                    <span>${PeoplyUI.escapeHtml(m.label)}</span>
                    <small class="text-muted">${PeoplyUI.escapeHtml(m.section)}</small>
                  </a>`
                )
                .join('')
            : '<div class="text-muted text-center py-2" style="font-size:12px;">No matching modules</div>';
          searchResults.classList.remove('d-none');
        };
        searchInput.addEventListener('input', (e) => renderQuickResults(e.target.value));
        searchInput.addEventListener('focus', (e) => {
          if (e.target.value.trim()) renderQuickResults(e.target.value);
        });
        document.addEventListener('click', (e) => {
          if (!e.target.closest('.topbar-search')) searchResults.classList.add('d-none');
        });
      }

      document.addEventListener('keydown', (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
          e.preventDefault();
          searchInput.focus();
          searchInput.select();
        } else if (e.key === 'Escape' && searchResults) {
          searchResults.classList.add('d-none');
          searchInput.blur();
        }
      });
    }

    const mainEl = document.querySelector('.peoply-main');
    if (mainEl && !mainEl.querySelector('.peoply-footer')) {
      const footer = document.createElement('footer');
      footer.className = 'peoply-footer';
      footer.style.cssText = 'margin-top:auto;padding:16px 24px 20px;text-align:center;font-size:12.5px;color:var(--text-muted);border-top:1px solid var(--border-color);width:100%;';
      footer.innerHTML = 'PEOPLY HRMS &bull; <span class="dev-credit-shine">Developed by Santhosh</span>';
      mainEl.appendChild(footer);
    }

    loadTopbarNotifications();
    if (window.lucide) lucide.createIcons();
    return user;
  }

  async function loadTopbarNotifications(force = false) {
    const renderNotifs = (data) => {
      const items = PeoplyUI.unwrapList(data);
      const unread = items.filter((n) => !n.is_read).length;
      const badge = document.getElementById('topbarNotifCount');
      const list = document.getElementById('topbarNotifList');
      if (badge) {
        badge.textContent = unread;
        badge.classList.toggle('d-none', unread === 0);
      }
      if (list) {
        list.innerHTML = items.length
          ? items.slice(0, 6).map((n) => `
            <div class="p-2 rounded mb-1" style="background:${n.is_read ? 'transparent' : 'var(--forest-green-soft)'};font-size:12.5px;">
              <div class="fw-semibold">${PeoplyUI.escapeHtml(n.title)}</div>
              <div class="text-muted" style="font-size:11.5px;">${PeoplyUI.escapeHtml(n.message)}</div>
            </div>`).join('')
          : '<div class="text-muted text-center py-3" style="font-size:12px;">No notifications yet</div>';
      }
      const markBtn = document.getElementById('markAllReadBtn');
      if (markBtn) {
        markBtn.onclick = async () => {
          await PeoplyAPI.post('/notifications/items/mark_all_read/', {});
          try { sessionStorage.removeItem('peoply_notifs_cache'); } catch {}
          loadTopbarNotifications(true);
        };
      }
    };

    try {
      const hit = !force && JSON.parse(sessionStorage.getItem('peoply_notifs_cache') || 'null');
      if (hit && Date.now() - hit.ts < 120000) {
        renderNotifs(hit.data);
        return;
      }
    } catch {}

    try {
      const data = await PeoplyAPI.get('/notifications/items/');
      try { sessionStorage.setItem('peoply_notifs_cache', JSON.stringify({ ts: Date.now(), data })); } catch {}
      renderNotifs(data);
    } catch {}
  }

  return { init, getDashboardHome };
})();

