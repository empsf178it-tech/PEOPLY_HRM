/**
 * PEOPLY Offline / Frontend-Only Demo Fallback
 * Used automatically when no Django backend server is running on port 8000.
 * Once backend/ is restored, PeoplyAPI automatically uses the live REST API.
 */
var PeoplyDemoMock = window.PeoplyDemoMock = (() => {
  const USERS = {
    'superadmin@peoply.local': {
      id: 1, email: 'superadmin@peoply.local', full_name: 'Arjun Mehta',
      role_name: 'SUPER_ADMIN', role_display: 'Super Admin', employee_id: 1,
      employee_code: 'PEP-0001', department_name: 'Engineering', is_active: true,
      avatar_url: '../assets/images/avatars/pep_0001.jpg', theme_preference: 'light',
    },
    'hr@peoply.local': {
      id: 2, email: 'hr@peoply.local', full_name: 'Priya Nair',
      role_name: 'HR_ADMIN', role_display: 'HR Admin', employee_id: 2,
      employee_code: 'PEP-0002', department_name: 'People & Culture', is_active: true,
      avatar_url: '../assets/images/avatars/pep_0002.jpg', theme_preference: 'light',
    },
    'manager@peoply.local': {
      id: 3, email: 'manager@peoply.local', full_name: 'Rohan Kulkarni',
      role_name: 'MANAGER', role_display: 'Manager', employee_id: 3,
      employee_code: 'PEP-0003', department_name: 'Engineering', is_active: true,
      avatar_url: '../assets/images/avatars/pep_0003.jpg', theme_preference: 'light',
    },
    'employee@peoply.local': {
      id: 4, email: 'employee@peoply.local', full_name: 'Ananya Sharma',
      role_name: 'EMPLOYEE', role_display: 'Employee', employee_id: 4,
      employee_code: 'PEP-0004', department_name: 'Engineering', is_active: true,
      avatar_url: '../assets/images/avatars/pep_0004.jpg', theme_preference: 'light',
    },
  };

  const EMPLOYEES = [
    { id: 1, employee_id: 'PEP-0001', full_name: 'Arjun Mehta', email: 'superadmin@peoply.local', phone: '+91 98450 12345', department: 1, department_name: 'Engineering', designation: 1, designation_title: 'VP of Engineering', manager_name: null, joining_date: '2024-12-18', employment_type: 'FULL_TIME', employment_status: 'ACTIVE', profile_photo: '../assets/images/avatars/pep_0001.jpg', bank_name: 'HDFC Bank' },
    { id: 2, employee_id: 'PEP-0002', full_name: 'Priya Nair', email: 'hr@peoply.local', phone: '+91 98450 12346', department: 2, department_name: 'People & Culture', designation: 2, designation_title: 'HR Business Partner', manager_name: 'Arjun Mehta', joining_date: '2025-06-15', employment_type: 'FULL_TIME', employment_status: 'ACTIVE', profile_photo: '../assets/images/avatars/pep_0002.jpg', bank_name: 'HDFC Bank' },
    { id: 3, employee_id: 'PEP-0003', full_name: 'Rohan Kulkarni', email: 'manager@peoply.local', phone: '+91 98450 12347', department: 1, department_name: 'Engineering', designation: 3, designation_title: 'Engineering Manager', manager_name: 'Arjun Mehta', joining_date: '2025-09-10', employment_type: 'FULL_TIME', employment_status: 'ACTIVE', profile_photo: '../assets/images/avatars/pep_0003.jpg', bank_name: 'ICICI Bank' },
    { id: 4, employee_id: 'PEP-0004', full_name: 'Ananya Sharma', email: 'employee@peoply.local', phone: '+91 98450 12348', department: 1, department_name: 'Engineering', designation: 4, designation_title: 'Senior Software Engineer', manager_name: 'Rohan Kulkarni', joining_date: '2026-05-20', employment_type: 'FULL_TIME', employment_status: 'ACTIVE', profile_photo: '../assets/images/avatars/pep_0004.jpg', bank_name: 'HDFC Bank' },
    { id: 5, employee_id: 'PEP-0005', full_name: 'Vikram Rao', email: 'vikram.rao@peoply.local', phone: '+91 98450 12349', department: 1, department_name: 'Engineering', designation: 4, designation_title: 'Senior Software Engineer', manager_name: 'Rohan Kulkarni', joining_date: '2026-11-20', employment_type: 'FULL_TIME', employment_status: 'ACTIVE', profile_photo: '../assets/images/avatars/pep_0005.jpg', bank_name: 'SBI' },
    { id: 6, employee_id: 'PEP-0006', full_name: 'Kavya Iyer', email: 'kavya.iyer@peoply.local', phone: '+91 98450 12350', department: 4, department_name: 'Product Design', designation: 5, designation_title: 'Lead Product Designer', manager_name: 'Arjun Mehta', joining_date: '2026-08-10', employment_type: 'FULL_TIME', employment_status: 'ACTIVE', profile_photo: '../assets/images/avatars/pep_0006.jpg', bank_name: 'Axis Bank' },
    { id: 7, employee_id: 'PEP-0007', full_name: 'Siddharth Sen', email: 'siddharth.sen@peoply.local', phone: '+91 98450 12351', department: 3, department_name: 'Finance & Payroll', designation: 6, designation_title: 'Finance Controller', manager_name: 'Arjun Mehta', joining_date: '2026-02-11', employment_type: 'FULL_TIME', employment_status: 'ACTIVE', profile_photo: '../assets/images/avatars/pep_0007.jpg', bank_name: 'HDFC Bank' },
  ];

  const DEPARTMENTS = [
    { id: 1, code: 'ENG', name: 'Engineering', head_name: 'Arjun Mehta', employee_count: 4 },
    { id: 2, code: 'PNC', name: 'People & Culture', head_name: 'Priya Nair', employee_count: 1 },
    { id: 3, code: 'FIN', name: 'Finance & Payroll', head_name: 'Siddharth Sen', employee_count: 1 },
    { id: 4, code: 'DES', name: 'Product Design', head_name: 'Kavya Iyer', employee_count: 1 },
  ];

  const DESIGNATIONS = [
    { id: 1, title: 'VP of Engineering', department: 1, department_name: 'Engineering', level: 'L7' },
    { id: 2, title: 'HR Business Partner', department: 2, department_name: 'People & Culture', level: 'L5' },
    { id: 3, title: 'Engineering Manager', department: 1, department_name: 'Engineering', level: 'L6' },
    { id: 4, title: 'Senior Software Engineer', department: 1, department_name: 'Engineering', level: 'L4' },
    { id: 5, title: 'Lead Product Designer', department: 4, department_name: 'Product Design', level: 'L5' },
    { id: 6, title: 'Finance Controller', department: 3, department_name: 'Finance & Payroll', level: 'L6' },
  ];

  const SHIFTS = [
    { id: 1, name: 'General Day Shift', start_time: '09:30:00', end_time: '18:30:00', grace_minutes: 15, weekly_off_days: ['SAT', 'SUN'], employee_count: 7 },
    { id: 2, name: 'APAC Overlap Shift', start_time: '07:30:00', end_time: '16:30:00', grace_minutes: 15, weekly_off_days: ['SAT', 'SUN'], employee_count: 0 },
  ];

  const LEAVE_TYPES = [
    { id: 1, code: 'AL', name: 'Annual Leave', days_per_year: 18, is_paid: true, carry_forward: true },
    { id: 2, code: 'CL', name: 'Casual Leave', days_per_year: 10, is_paid: true, carry_forward: false },
    { id: 3, code: 'SL', name: 'Sick Leave', days_per_year: 8, is_paid: true, carry_forward: false },
  ];

  const LEAVE_REQUESTS = [
    { id: 1, employee: 4, employee_code: 'PEP-0004', employee_name: 'Ananya Sharma', leave_type: 2, leave_type_name: 'Casual Leave', start_date: '2026-12-13', end_date: '2026-12-14', total_days: '2.0', reason: 'Family function out of town', status: 'PENDING_MANAGER' },
    { id: 2, employee: 5, employee_code: 'PEP-0005', employee_name: 'Vikram Rao', leave_type: 1, leave_type_name: 'Annual Leave', start_date: '2026-12-28', end_date: '2026-12-30', total_days: '3.0', reason: 'Year-end travel', status: 'APPROVED' },
  ];

  const HOLIDAYS = [
    { id: 1, name: 'PEOPLY Foundation Day', date: '2026-12-22', holiday_type: 'COMPANY' },
    { id: 2, name: 'Christmas Day', date: '2026-12-25', holiday_type: 'PUBLIC' },
  ];

  const JOB_OPENINGS = [
    { id: 1, title: 'Senior Full-Stack Engineer', department: 1, department_name: 'Engineering', location: 'Bengaluru / Hybrid', positions_count: 2, candidate_count: 2, status: 'OPEN' },
    { id: 2, title: 'Product Designer', department: 4, department_name: 'Product Design', location: 'Bengaluru / Remote', positions_count: 1, candidate_count: 1, status: 'OPEN' },
    { id: 3, title: 'People Operations Specialist', department: 2, department_name: 'People & Culture', location: 'Mumbai / On-site', positions_count: 1, candidate_count: 0, status: 'OPEN' },
    { id: 4, title: 'Payroll & Compliance Analyst', department: 3, department_name: 'Finance & Payroll', location: 'Bengaluru / Hybrid', positions_count: 1, candidate_count: 0, status: 'OPEN' },
  ];

  const CANDIDATES = [
    { id: 1, full_name: 'Neha Verma', email: 'neha.verma@example.com', job_opening: 1, job_title: 'Senior Full-Stack Engineer', source: 'LinkedIn', stage: 'INTERVIEW' },
    { id: 2, full_name: 'Aditya Joshi', email: 'aditya.joshi@example.com', job_opening: 1, job_title: 'Senior Full-Stack Engineer', source: 'Referral', stage: 'SCREENING' },
    { id: 3, full_name: 'Meera Krishnan', email: 'meera.krishnan@example.com', job_opening: 2, job_title: 'Product Designer', source: 'Portfolio', stage: 'OFFERED' },
  ];

  const ATTENDANCE_LOGS = [
    { id: 1, employee: 4, employee_code: 'PEP-0004', employee_name: 'Ananya Sharma', date: '2026-12-09', check_in: '2026-12-09T09:28:00', check_out: null, break_minutes: 0, working_hours: 3.5, status: 'PRESENT' },
    { id: 2, employee: 5, employee_code: 'PEP-0005', employee_name: 'Vikram Rao', date: '2026-12-09', check_in: '2026-12-09T09:48:00', check_out: null, break_minutes: 15, working_hours: 3.2, status: 'LATE' },
    { id: 3, employee: 4, employee_code: 'PEP-0004', employee_name: 'Ananya Sharma', date: '2026-12-08', check_in: '2026-12-08T09:25:00', check_out: '2026-12-08T18:35:00', break_minutes: 30, working_hours: 8.67, status: 'PRESENT' },
  ];

  const ATTENDANCE_CORRECTIONS = [
    { id: 1, employee: 5, employee_name: 'Vikram Rao', date: '2026-12-08', requested_check_in: '09:30', requested_check_out: '18:30', reason: 'Biometric sync delay at main gate', status: 'PENDING' },
  ];

  const PAYROLL_RECORDS = [
    { id: 1, month: 11, year: 2026, employee: 4, employee_code: 'PEP-0004', employee_name: 'Ananya Sharma', gross_salary: 107250, total_deductions: 8000, net_salary: 99250, status: 'PAID' },
    { id: 2, month: 11, year: 2026, employee: 5, employee_code: 'PEP-0005', employee_name: 'Vikram Rao', gross_salary: 95000, total_deductions: 7100, net_salary: 87900, status: 'PAID' },
  ];

  const SALARY_STRUCTURES = [
    { id: 1, employee: 4, employee_name: 'Ananya Sharma', basic_salary: 55000, hra: 27500, special_allowance: 24750, pf_applicable: true, esi_applicable: false, tds_monthly: 5800 },
    { id: 2, employee: 5, employee_name: 'Vikram Rao', basic_salary: 48000, hra: 24000, special_allowance: 23000, pf_applicable: true, esi_applicable: false, tds_monthly: 4900 },
  ];

  const PERFORMANCE_GOALS = [
    { id: 1, employee: 4, employee_name: 'Ananya Sharma', title: 'Reduce API p95 latency by 30%', target_date: '2026-12-31', progress: 75, status: 'IN_PROGRESS' },
    { id: 2, employee: 5, employee_name: 'Vikram Rao', title: 'Complete Design System accessibility audit', target_date: '2026-12-20', progress: 100, status: 'COMPLETED' },
  ];

  const PERFORMANCE_REVIEWS = [
    { id: 1, employee: 4, employee_name: 'Ananya Sharma', reviewer_name: 'Rohan Kulkarni', review_period: 'H2 2026', rating: 4.5, feedback: 'Consistently delivers high-quality architecture and mentors junior engineers.', created_at: '2026-12-01' },
  ];

  const DOCUMENTS = [
    { id: 1, employee: 4, employee_name: 'Ananya Sharma', title: 'Employment Offer Letter', category: 'CONTRACT', created_at: '2026-05-20', expiry_date: null },
    { id: 2, employee: 4, employee_name: 'Ananya Sharma', title: 'PAN & Identity Verification', category: 'ID_PROOF', created_at: '2026-05-21', expiry_date: null },
    { id: 3, employee: 5, employee_name: 'Vikram Rao', title: 'NDA & Confidentiality Agreement', category: 'POLICY', created_at: '2026-11-20', expiry_date: '2028-11-20' },
  ];

  const NOTIFICATIONS = [
    { id: 1, title: 'Welcome to PEOPLY', message: 'Frontend demo mode active.', is_read: false, created_at: new Date().toISOString() },
    { id: 2, title: 'Payroll Processed', message: 'November 2026 payslips are ready for download.', is_read: false, created_at: '2026-12-01T10:00:00Z' },
  ];

  const ANNOUNCEMENTS = [
    { id: 1, title: 'Welcome to PEOPLY Enterprise HRMS', priority: 'HIGH', content: 'All attendance, leave requests, and payslips are centralized on PEOPLY.', created_at: '2026-12-01' },
    { id: 2, title: 'Year-End Holiday Schedule', priority: 'NORMAL', content: 'PEOPLY Foundation Day (Dec 22) and Christmas Day (Dec 25) are company holidays.', created_at: '2026-12-05' },
  ];

  const SETTINGS = {
    company_name: 'PEOPLY Technologies Pvt. Ltd.',
    tagline: 'People. Work. Growth.',
    email: 'hr@peoply.local',
    phone: '+91 80 4123 9800',
    address: 'Indiranagar 100ft Road, Bengaluru 560038',
    work_start_time: '09:30',
    work_end_time: '18:30',
    grace_period_minutes: 15,
    leave_approval_levels: 2,
    pf_employee_rate: 12.0,
    esi_employee_rate: 0.75,
    esi_salary_limit: 21000,
    professional_tax_amount: 200,
  };

  const ROLES = [
    { display_name: 'Super Admin', description: 'Full platform, payroll, and system configuration access', permissions: ['all_modules', 'system_settings', 'user_management', 'payroll_run'] },
    { display_name: 'HR Admin', description: 'Workforce, leave, recruitment, documents, and payroll operations', permissions: ['employees_manage', 'leaves_approve', 'payroll_manage', 'recruitment_manage'] },
    { display_name: 'Manager', description: 'Team visibility, attendance, leave approvals, and reviews', permissions: ['team_view', 'leaves_approve_team', 'performance_review'] },
    { display_name: 'Employee', description: 'Self-service attendance, leaves, payslips, and profile', permissions: ['self_attendance', 'self_leave', 'self_payslips'] },
  ];

  const todayState = {
    checked_in: true,
    checked_out: false,
    check_in: '2026-12-09T09:28:00',
    check_out: null,
    break_minutes: 0,
    working_hours: 3.5,
    status: 'PRESENT',
    on_break: false,
  };

  const DEMO_STORAGE_KEY = 'peoply_demo_state_v1';

  function saveState() {
    try {
      localStorage.setItem(
        DEMO_STORAGE_KEY,
        JSON.stringify({
          USERS, EMPLOYEES, DEPARTMENTS, DESIGNATIONS, SHIFTS,
          LEAVE_TYPES, LEAVE_REQUESTS, HOLIDAYS, JOB_OPENINGS, CANDIDATES,
          ATTENDANCE_LOGS, ATTENDANCE_CORRECTIONS, PAYROLL_RECORDS,
          SALARY_STRUCTURES, PERFORMANCE_GOALS, PERFORMANCE_REVIEWS,
          DOCUMENTS, NOTIFICATIONS, ANNOUNCEMENTS, SETTINGS, todayState,
        })
      );
    } catch {}
  }

  function loadState() {
    try {
      const raw = localStorage.getItem(DEMO_STORAGE_KEY);
      if (!raw) return;
      const saved = JSON.parse(raw);
      const replaceArr = (target, src) => {
        if (Array.isArray(src)) target.splice(0, target.length, ...src);
      };
      if (saved.USERS && typeof saved.USERS === 'object') Object.assign(USERS, saved.USERS);
      replaceArr(EMPLOYEES, saved.EMPLOYEES);
      replaceArr(DEPARTMENTS, saved.DEPARTMENTS);
      replaceArr(DESIGNATIONS, saved.DESIGNATIONS);
      replaceArr(SHIFTS, saved.SHIFTS);
      replaceArr(LEAVE_TYPES, saved.LEAVE_TYPES);
      replaceArr(LEAVE_REQUESTS, saved.LEAVE_REQUESTS);
      replaceArr(HOLIDAYS, saved.HOLIDAYS);
      replaceArr(JOB_OPENINGS, saved.JOB_OPENINGS);
      replaceArr(CANDIDATES, saved.CANDIDATES);
      replaceArr(ATTENDANCE_LOGS, saved.ATTENDANCE_LOGS);
      replaceArr(ATTENDANCE_CORRECTIONS, saved.ATTENDANCE_CORRECTIONS);
      replaceArr(PAYROLL_RECORDS, saved.PAYROLL_RECORDS);
      replaceArr(SALARY_STRUCTURES, saved.SALARY_STRUCTURES);
      replaceArr(PERFORMANCE_GOALS, saved.PERFORMANCE_GOALS);
      replaceArr(PERFORMANCE_REVIEWS, saved.PERFORMANCE_REVIEWS);
      replaceArr(DOCUMENTS, saved.DOCUMENTS);
      replaceArr(NOTIFICATIONS, saved.NOTIFICATIONS);
      replaceArr(ANNOUNCEMENTS, saved.ANNOUNCEMENTS);
      if (saved.SETTINGS) Object.assign(SETTINGS, saved.SETTINGS);
      if (saved.todayState) Object.assign(todayState, saved.todayState);
    } catch {}
  }

  loadState();

  function buildSimplePdf(title, lines) {
    const clean = (s) => String(s ?? '').replace(/[^\x20-\x7E]/g, '-').replace(/\\/g, '\\\\').replace(/\(/g, '\\(').replace(/\)/g, '\\)');
    const ops = ['BT', '/F1 16 Tf', '50 760 Td', `(${clean(title)}) Tj`, '/F1 11 Tf', '0 -26 Td'];
    lines.forEach((line, idx) => {
      if (idx > 0) ops.push('0 -18 Td');
      ops.push(`(${clean(line)}) Tj`);
    });
    ops.push('ET');
    const stream = ops.join('\n');
    const objects = [
      '1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n',
      '2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n',
      '3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n',
      `4 0 obj\n<< /Length ${stream.length} >>\nstream\n${stream}\nendstream\nendobj\n`,
      '5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n',
    ];
    let pdf = '%PDF-1.4\n';
    const offsets = [0];
    objects.forEach((obj) => {
      offsets.push(pdf.length);
      pdf += obj;
    });
    const xrefStart = pdf.length;
    pdf += `xref\n0 ${objects.length + 1}\n0000000000 65535 f \n`;
    for (let i = 1; i <= objects.length; i++) {
      pdf += `${String(offsets[i]).padStart(10, '0')} 00000 n \n`;
    }
    pdf += `trailer\n<< /Size ${objects.length + 1} /Root 1 0 R >>\nstartxref\n${xrefStart}\n%%EOF`;
    const bytes = new Uint8Array(pdf.length);
    for (let i = 0; i < pdf.length; i++) bytes[i] = pdf.charCodeAt(i) & 0xff;
    return bytes;
  }

  function numberToWordsINR(num) {
    const n = Math.round(Number(num) || 0);
    if (n === 0) return 'Zero Rupees Only';
    const ones = ['', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten',
      'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen', 'Seventeen', 'Eighteen', 'Nineteen'];
    const tens = ['', '', 'Twenty', 'Thirty', 'Forty', 'Fifty', 'Sixty', 'Seventy', 'Eighty', 'Ninety'];
    const twoDigits = (x) => (x < 20 ? ones[x] : tens[Math.floor(x / 10)] + (x % 10 ? ' ' + ones[x % 10] : ''));
    const threeDigits = (x) => {
      const h = Math.floor(x / 100);
      const r = x % 100;
      return (h ? ones[h] + ' Hundred' + (r ? ' ' : '') : '') + (r ? twoDigits(r) : '');
    };
    const parts = [];
    const crore = Math.floor(n / 10000000);
    const lakh = Math.floor((n % 10000000) / 100000);
    const thousand = Math.floor((n % 100000) / 1000);
    const rest = n % 1000;
    if (crore) parts.push(twoDigits(crore) + ' Crore');
    if (lakh) parts.push(twoDigits(lakh) + ' Lakh');
    if (thousand) parts.push(twoDigits(thousand) + ' Thousand');
    if (rest) parts.push(threeDigits(rest));
    return parts.join(' ') + ' Rupees Only';
  }

  function buildPayslipPdf(rec, emp, sal) {
    const clean = (s) => String(s ?? '').replace(/[^\x20-\x7E]/g, '-').replace(/\\/g, '\\\\').replace(/\(/g, '\\(').replace(/\)/g, '\\)');
    const fmt = (v) => Number(v || 0).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
    const monthName = MONTHS[(Number(rec.month) || 1) - 1] || 'Month';
    const refNo = `PSL-${rec.year}${String(rec.month).padStart(2, '0')}-${rec.employee_code}`;

    const gross = Number(rec.gross_salary || 0);
    const totalDed = Number(rec.total_deductions || 0);
    const net = Number(rec.net_salary || (gross - totalDed));

    const basic = sal ? Number(sal.basic_salary || 0) : Math.round(gross * 0.50);
    const hra = sal ? Number(sal.hra || 0) : Math.round(gross * 0.25);
    const special = Math.max(0, gross - basic - hra);

    const pf = sal && sal.pf_applicable === false ? 0 : Math.min(1800, totalDed);
    const pt = totalDed >= 2000 ? 200 : 0;
    const tds = Math.max(0, totalDed - pf - pt);

    const ops = [];
    const rgbFill = (r, g, b) => ops.push(`${(r / 255).toFixed(3)} ${(g / 255).toFixed(3)} ${(b / 255).toFixed(3)} rg`);
    const rgbStroke = (r, g, b) => ops.push(`${(r / 255).toFixed(3)} ${(g / 255).toFixed(3)} ${(b / 255).toFixed(3)} RG`);
    const rect = (x, y, w, h, mode = 'f') => ops.push(`${x} ${y} ${w} ${h} re ${mode}`);
    const line = (x1, y1, x2, y2) => ops.push(`${x1} ${y1} m ${x2} ${y2} l S`);
    const text = (x, y, str, font = 'F1', size = 9) => {
      ops.push(`BT /${font} ${size} Tf ${x} ${y} Td (${clean(str)}) Tj ET`);
    };
    const textRight = (xRight, y, str, font = 'F1', size = 9) => {
      const raw = String(str ?? '');
      const factor = font === 'F2' ? 0.58 : 0.50;
      const approxW = raw.length * size * factor;
      text((xRight - approxW).toFixed(1), y, raw, font, size);
    };

    const M = 40;
    const PW = 595;
    const CW = PW - 2 * M; // 515

    // Outer page border card
    rgbStroke(231, 229, 228);
    ops.push('0.8 w');
    rect(M, 130, CW, 672, 'S');

    // Header Banner (#1C1917)
    rgbFill(28, 25, 23);
    rect(M, 722, CW, 80, 'f');
    // Orange bottom accent bar (#FF6B00)
    rgbFill(255, 107, 0);
    rect(M, 719, CW, 3, 'f');

    // Brand Left
    rgbFill(255, 255, 255);
    text(M + 18, 766, 'PEOPLY', 'F2', 18);
    rgbFill(253, 186, 116);
    text(M + 18, 750, 'People. Work. Growth.', 'F1', 8.5);
    rgbFill(214, 211, 209);
    text(M + 18, 735, 'PEOPLY Enterprise HRMS  |  Bengaluru, India', 'F1', 8);

    // Payslip Title Right
    rgbFill(255, 149, 0);
    textRight(M + CW - 18, 766, 'SALARY PAYSLIP', 'F2', 13);
    rgbFill(255, 255, 255);
    textRight(M + CW - 18, 750, `${monthName} ${rec.year}`, 'F2', 9.5);
    rgbFill(214, 211, 209);
    textRight(M + CW - 18, 735, `Ref: ${refNo}`, 'F1', 8);

    // Pay Period / Status Strip (#FFF7ED)
    rgbFill(255, 247, 237);
    rgbStroke(254, 215, 170);
    ops.push('0.8 w');
    rect(M + 16, 680, CW - 32, 26, 'B');
    rgbFill(87, 83, 78);
    text(M + 26, 689, `Pay Period: ${monthName} ${rec.year}`, 'F2', 8.5);
    text(M + 215, 689, 'Paid Days: 22 / 22', 'F1', 8.5);
    rgbFill(234, 88, 12);
    textRight(M + CW - 26, 689, `Status: ${rec.status || 'PAID'}`, 'F2', 8.5);

    // Section: Employee Details
    rgbFill(28, 25, 23);
    text(M + 16, 656, 'EMPLOYEE DETAILS', 'F2', 9.5);

    const empRows = [
      ['Employee ID', rec.employee_code || emp?.employee_id || '-', 'Employee Name', rec.employee_name || emp?.full_name || '-'],
      ['Department', emp?.department_name || 'Engineering', 'Designation', emp?.designation_title || 'Software Engineer'],
      ['Date of Joining', emp?.joining_date || '-', 'Bank Name', emp?.bank_name || 'HDFC Bank'],
      ['Work Email', emp?.email || '-', 'Employment Type', (emp?.employment_type || 'FULL_TIME').replace('_', ' ')],
    ];
    const rowH = 22;
    const cW1 = 88;
    const cW2 = 153.5;
    const tblX = M + 16;
    const tblW = CW - 32; // 483
    let curY = 648;

    empRows.forEach((r) => {
      const yBot = curY - rowH;
      // Label cells shaded
      rgbFill(245, 245, 244);
      rect(tblX, yBot, cW1, rowH, 'f');
      rect(tblX + cW1 + cW2, yBot, cW1, rowH, 'f');
      // Borders
      rgbStroke(231, 229, 228);
      ops.push('0.6 w');
      rect(tblX, yBot, tblW, rowH, 'S');
      line(tblX + cW1, yBot, tblX + cW1, curY);
      line(tblX + cW1 + cW2, yBot, tblX + cW1 + cW2, curY);
      line(tblX + cW1 * 2 + cW2, yBot, tblX + cW1 * 2 + cW2, curY);

      rgbFill(87, 83, 78);
      text(tblX + 7, yBot + 7, r[0], 'F1', 8.2);
      text(tblX + cW1 + cW2 + 7, yBot + 7, r[2], 'F1', 8.2);
      rgbFill(28, 25, 23);
      text(tblX + cW1 + 7, yBot + 7, r[1], 'F2', 8.2);
      text(tblX + cW1 * 2 + cW2 + 7, yBot + 7, r[3], 'F2', 8.2);
      curY = yBot;
    });

    // Section: Earnings & Deductions Table
    curY -= 24;
    rgbFill(28, 25, 23);
    text(tblX, curY, 'EARNINGS & DEDUCTIONS BREAKDOWN', 'F2', 9.5);
    curY -= 8;

    const halfW = tblW / 2; // 241.5
    const amtCol = 85;
    const lblCol = halfW - amtCol; // 156.5

    // Table Header
    rgbFill(28, 25, 23);
    rect(tblX, curY - 24, tblW, 24, 'f');
    rgbFill(255, 255, 255);
    text(tblX + 8, curY - 15, 'Earnings', 'F2', 8.5);
    textRight(tblX + halfW - 8, curY - 15, 'Amount (INR)', 'F2', 8.5);
    text(tblX + halfW + 8, curY - 15, 'Deductions', 'F2', 8.5);
    textRight(tblX + tblW - 8, curY - 15, 'Amount (INR)', 'F2', 8.5);
    curY -= 24;

    const finRows = [
      ['Basic Salary', fmt(basic), 'Provident Fund (PF)', fmt(pf)],
      ['House Rent Allowance (HRA)', fmt(hra), 'Professional Tax (PT)', fmt(pt)],
      ['Special Allowance', fmt(special), 'Income Tax (TDS)', fmt(tds)],
      ['Overtime / Bonus', fmt(0), 'ESI / Other Deductions', fmt(0)],
    ];

    finRows.forEach((r, idx) => {
      const yBot = curY - 22;
      if (idx % 2 === 1) {
        rgbFill(250, 250, 249);
        rect(tblX, yBot, tblW, 22, 'f');
      }
      rgbStroke(231, 229, 228);
      ops.push('0.6 w');
      rect(tblX, yBot, tblW, 22, 'S');
      line(tblX + halfW, yBot, tblX + halfW, curY);
      line(tblX + lblCol, yBot, tblX + lblCol, curY);
      line(tblX + halfW + lblCol, yBot, tblX + halfW + lblCol, curY);

      rgbFill(55, 65, 81);
      text(tblX + 8, yBot + 7, r[0], 'F1', 8.3);
      text(tblX + halfW + 8, yBot + 7, r[2], 'F1', 8.3);
      rgbFill(28, 25, 23);
      textRight(tblX + halfW - 8, yBot + 7, r[1], 'F1', 8.3);
      textRight(tblX + tblW - 8, yBot + 7, r[3], 'F1', 8.3);
      curY = yBot;
    });

    // Totals Row
    const totBot = curY - 24;
    rgbFill(245, 245, 244);
    rgbStroke(214, 211, 209);
    ops.push('0.8 w');
    rect(tblX, totBot, tblW, 24, 'B');
    line(tblX + halfW, totBot, tblX + halfW, curY);
    rgbFill(28, 25, 23);
    text(tblX + 8, totBot + 8, 'Gross Earnings', 'F2', 8.8);
    textRight(tblX + halfW - 8, totBot + 8, fmt(gross), 'F2', 8.8);
    text(tblX + halfW + 8, totBot + 8, 'Total Deductions', 'F2', 8.8);
    textRight(tblX + tblW - 8, totBot + 8, fmt(totalDed), 'F2', 8.8);
    curY = totBot;

    // Net Payable Box (#FFF7ED with #FF6B00 left bar)
    curY -= 20;
    const netH = 56;
    const netBot = curY - netH;
    rgbFill(255, 247, 237);
    rgbStroke(254, 215, 170);
    ops.push('1.0 w');
    rect(tblX, netBot, tblW, netH, 'B');
    rgbFill(255, 107, 0);
    rect(tblX, netBot, 4, netH, 'f');

    rgbFill(87, 83, 78);
    text(tblX + 14, netBot + 36, 'NET PAYABLE SALARY', 'F2', 8.5);
    rgbFill(28, 25, 23);
    text(tblX + 14, netBot + 16, `In Words: ${numberToWordsINR(net)}`, 'F1', 8.0);
    rgbFill(234, 88, 12);
    textRight(tblX + tblW - 14, netBot + 24, `INR ${fmt(net)}`, 'F2', 15);

    // Footer
    rgbStroke(231, 229, 228);
    ops.push('0.6 w');
    line(tblX, 185, tblX + tblW, 185);
    rgbFill(120, 113, 108);
    text(tblX, 168, 'This is a computer-generated payslip from PEOPLY HRMS and does not require a physical signature.', 'F1', 7.8);
    text(tblX, 154, 'Confidential  |  For Employee Use Only', 'F1', 7.5);

    const stream = ops.join('\n');
    const objects = [
      '1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n',
      '2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n',
      '3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> >>\nendobj\n',
      `4 0 obj\n<< /Length ${stream.length} >>\nstream\n${stream}\nendstream\nendobj\n`,
      '5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n',
      '6 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n',
    ];
    let pdf = '%PDF-1.4\n';
    const offsets = [0];
    objects.forEach((obj) => {
      offsets.push(pdf.length);
      pdf += obj;
    });
    const xrefStart = pdf.length;
    pdf += `xref\n0 ${objects.length + 1}\n0000000000 65535 f \n`;
    for (let i = 1; i <= objects.length; i++) {
      pdf += `${String(offsets[i]).padStart(10, '0')} 00000 n \n`;
    }
    pdf += `trailer\n<< /Size ${objects.length + 1} /Root 1 0 R >>\nstartxref\n${xrefStart}\n%%EOF`;
    const bytes = new Uint8Array(pdf.length);
    for (let i = 0; i < pdf.length; i++) bytes[i] = pdf.charCodeAt(i) & 0xff;
    return bytes;
  }

  function currentUser() {
    try { return JSON.parse(localStorage.getItem('peoply_user')) || USERS['employee@peoply.local']; }
    catch { return USERS['employee@peoply.local']; }
  }

  function parseQuery(endpoint) {
    const idx = endpoint.indexOf('?');
    return idx >= 0 ? new URLSearchParams(endpoint.slice(idx + 1)) : new URLSearchParams();
  }

  function buildReportSummary(params) {
    const type = params.get('type') || 'employees';
    const deptFilter = params.get('department');
    const emps = deptFilter ? EMPLOYEES.filter((e) => String(e.department) === String(deptFilter)) : EMPLOYEES;

    switch (type) {
      case 'attendance':
        return {
          title: 'Attendance Summary Report (Demo)',
          headers: ['Employee ID', 'Name', 'Date', 'Status', 'Working Hours'],
          rows: ATTENDANCE_LOGS.map((a) => [a.employee_code, a.employee_name, a.date, a.status, String(a.working_hours)]),
          count: ATTENDANCE_LOGS.length,
        };
      case 'leaves':
        return {
          title: 'Leave Requests Report (Demo)',
          headers: ['Employee', 'Leave Type', 'From', 'To', 'Days', 'Status'],
          rows: LEAVE_REQUESTS.map((l) => [l.employee_name, l.leave_type_name, l.start_date, l.end_date, String(l.total_days), l.status]),
          count: LEAVE_REQUESTS.length,
        };
      case 'payroll':
        return {
          title: 'Payroll Disbursement Report (Demo)',
          headers: ['Code', 'Employee', 'Period', 'Gross (INR)', 'Deductions', 'Net (INR)', 'Status'],
          rows: PAYROLL_RECORDS.map((p) => [p.employee_code, p.employee_name, `${String(p.month).padStart(2, '0')}/${p.year}`, String(p.gross_salary), String(p.total_deductions), String(p.net_salary), p.status]),
          count: PAYROLL_RECORDS.length,
        };
      case 'departments':
        return {
          title: 'Department Headcount Report (Demo)',
          headers: ['Code', 'Department', 'Head', 'Employees'],
          rows: DEPARTMENTS.map((d) => [d.code, d.name, d.head_name, String(d.employee_count)]),
          count: DEPARTMENTS.length,
        };
      case 'recruitment':
        return {
          title: 'Recruitment Pipeline Report (Demo)',
          headers: ['Opening', 'Department', 'Location', 'Positions', 'Candidates', 'Status'],
          rows: JOB_OPENINGS.map((j) => [j.title, j.department_name, j.location, String(j.positions_count), String(j.candidate_count), j.status]),
          count: JOB_OPENINGS.length,
        };
      case 'performance':
        return {
          title: 'Performance Goals Report (Demo)',
          headers: ['Employee', 'Goal', 'Target Date', 'Progress %', 'Status'],
          rows: PERFORMANCE_GOALS.map((g) => [g.employee_name, g.title, g.target_date, `${g.progress}%`, g.status]),
          count: PERFORMANCE_GOALS.length,
        };
      case 'joining_exit':
        return {
          title: 'Joining & Exit Report (Demo)',
          headers: ['ID', 'Name', 'Department', 'Joining Date', 'Status'],
          rows: emps.map((e) => [e.employee_id, e.full_name, e.department_name, e.joining_date, e.employment_status]),
          count: emps.length,
        };
      default:
        return {
          title: 'Employee Directory Report (Demo)',
          headers: ['ID', 'Name', 'Department', 'Designation', 'Status'],
          rows: emps.map((e) => [e.employee_id, e.full_name, e.department_name, e.designation_title, e.employment_status]),
          count: emps.length,
        };
    }
  }

  function handle(method, endpoint, body) {
    const res = _handle(method, endpoint, body);
    if (String(method || 'GET').toUpperCase() !== 'GET') saveState();
    return res;
  }

  function _handle(method, endpoint, body) {
    const path = endpoint.split('?')[0];
    const params = parseQuery(endpoint);
    const u = currentUser();

    // Auth
    if (path === '/auth/login/') {
      const email = (body?.email || '').toLowerCase();
      const user = USERS[email];
      if (!user) throw new Error('Demo mode: use one of the quick-fill accounts.');
      if (!user.is_active) throw new Error('This account is deactivated.');
      return { success: true, access: 'demo-access-token', refresh: 'demo-refresh-token', user };
    }
    if (path === '/auth/me/') {
      if (method === 'PATCH' && body?.theme_preference) {
        u.theme_preference = body.theme_preference;
        localStorage.setItem('peoply_user', JSON.stringify(u));
      }
      return u;
    }
    if (path === '/auth/logout/') return { success: true };
    if (path === '/auth/change-password/') {
      return { success: true, message: 'Password updated (demo mode).' };
    }
    if (path === '/auth/forgot-password/' || path === '/auth/verify-otp/' || path === '/auth/reset-password/') {
      throw new Error('Cannot send real OTP email: Django backend is not reachable at ' + (localStorage.getItem('peoply_api_base') || 'http://127.0.0.1:8000/api/v1') + '.');
    }
    if (path === '/auth/settings/') {
      if (method === 'PATCH') {
        Object.assign(SETTINGS, body);
        return SETTINGS;
      }
      return SETTINGS;
    }
    if (path === '/auth/users/') return { results: Object.values(USERS) };
    if (path.startsWith('/auth/users/') && path.endsWith('/toggle_active/')) {
      const id = Number(path.split('/')[3]);
      const target = Object.values(USERS).find((x) => x.id === id);
      if (target) {
        target.is_active = !target.is_active;
        return { success: true, message: `${target.full_name} ${target.is_active ? 'activated' : 'deactivated'}.` };
      }
    }
    if (path === '/auth/roles/') return ROLES;

    // Dashboard
    if (path === '/reports/dashboard/') {
      if (u.role_name === 'SUPER_ADMIN' || u.role_name === 'HR_ADMIN') {
        return {
          role: u.role_name,
          kpis: {
            total_employees: EMPLOYEES.length,
            present_today: 6,
            absent_today: 0,
            on_leave_today: 1,
            new_joiners: 1,
            open_positions: JOB_OPENINGS.filter((j) => j.status === 'OPEN').length,
          },
          department_distribution: DEPARTMENTS.map((d) => ({ name: d.name, count: d.employee_count })),
          attendance_overview: [
            { date: '03 Dec', present: 7, late: 0 }, { date: '04 Dec', present: 6, late: 1 },
            { date: '07 Dec', present: 7, late: 0 }, { date: '08 Dec', present: 6, late: 0 },
            { date: '09 Dec', present: 6, late: 1 },
          ],
          pending_leave_approvals: LEAVE_REQUESTS.filter((l) => l.status.startsWith('PENDING')).map((l) => ({
            id: l.id, employee__full_name: l.employee_name, employee__employee_id: l.employee_code,
            leave_type__name: l.leave_type_name, start_date: l.start_date, end_date: l.end_date, total_days: l.total_days, status: l.status,
          })),
          upcoming_holidays: HOLIDAYS,
          recent_activities: [{ description: 'Frontend-only demo mode active (in-memory session).', user__full_name: 'PEOPLY UI', created_at: new Date().toISOString() }],
        };
      }
      if (u.role_name === 'MANAGER') {
        const team = EMPLOYEES.filter((e) => e.manager_name === u.full_name || e.manager_name === 'Rohan Kulkarni');
        return {
          role: 'MANAGER',
          kpis: {
            team_size: team.length,
            present_today: team.length,
            on_leave_today: 0,
            pending_approvals: LEAVE_REQUESTS.filter((l) => l.status === 'PENDING_MANAGER').length,
            avg_team_rating: 4.5,
          },
          pending_leave_approvals: LEAVE_REQUESTS.filter((l) => l.status === 'PENDING_MANAGER').map((l) => ({
            id: l.id, employee__full_name: l.employee_name, leave_type__name: l.leave_type_name,
            start_date: l.start_date, end_date: l.end_date, total_days: l.total_days,
          })),
          team_leave_calendar: LEAVE_REQUESTS.filter((l) => l.status === 'APPROVED').map((l) => ({
            employee__full_name: l.employee_name, leave_type__name: l.leave_type_name, start_date: l.start_date, end_date: l.end_date,
          })),
          team_members: team.map((e) => ({
            employee_id: e.employee_id, full_name: e.full_name, designation__title: e.designation_title,
          })),
        };
      }
      return {
        role: 'EMPLOYEE',
        today_attendance: todayState,
        leave_balances: LEAVE_TYPES.map((t) => ({ leave_type__name: t.name, remaining_days: t.days_per_year, allocated_days: t.days_per_year })),
        recent_leave_requests: LEAVE_REQUESTS.filter((l) => l.employee_code === u.employee_code || l.employee === 4).map((l) => ({
          leave_type__name: l.leave_type_name, start_date: l.start_date, end_date: l.end_date, total_days: l.total_days, status: l.status,
        })),
        latest_payslip: PAYROLL_RECORDS[0],
        upcoming_holidays: HOLIDAYS,
        announcements: ANNOUNCEMENTS,
      };
    }

    // Employees
    if (path === '/employees/') {
      if (method === 'POST') {
        const dept = DEPARTMENTS.find((d) => String(d.id) === String(body?.department)) || DEPARTMENTS[0];
        const desig = DESIGNATIONS.find((d) => String(d.id) === String(body?.designation)) || DESIGNATIONS[3];
        const nextId = EMPLOYEES.length + 1;
        const created = {
          id: nextId,
          employee_id: `PEP-${String(nextId).padStart(4, '0')}`,
          full_name: body?.full_name || 'New Employee',
          email: body?.email || `emp${nextId}@peoply.local`,
          phone: body?.phone || '',
          department: dept.id,
          department_name: dept.name,
          designation: desig.id,
          designation_title: desig.title,
          manager_name: 'Arjun Mehta',
          joining_date: body?.joining_date || new Date().toISOString().slice(0, 10),
          employment_type: body?.employment_type || 'FULL_TIME',
          employment_status: 'ACTIVE',
          profile_photo: null,
          bank_name: body?.bank_name || 'HDFC Bank',
        };
        EMPLOYEES.push(created);
        dept.employee_count += 1;
        return created;
      }
      let list = [...EMPLOYEES];
      if (params.get('my_team') === 'true') {
        list = list.filter((e) => e.manager_name === u.full_name || e.manager_name === 'Rohan Kulkarni');
      }
      const q = (params.get('search') || '').toLowerCase();
      if (q) {
        list = list.filter((e) => e.full_name.toLowerCase().includes(q) || e.employee_id.toLowerCase().includes(q) || e.email.toLowerCase().includes(q));
      }
      if (params.get('department')) {
        list = list.filter((e) => String(e.department) === String(params.get('department')));
      }
      if (params.get('employment_status')) {
        list = list.filter((e) => e.employment_status === params.get('employment_status'));
      }
      return { results: list };
    }
    if (path.startsWith('/employees/')) {
      const parts = path.split('/');
      const id = Number(parts[2]);
      const emp = EMPLOYEES.find((e) => e.id === id) || EMPLOYEES[0];
      if (path.endsWith('/offboard/') && emp) {
        emp.employment_status = 'OFFBOARDED';
        return { success: true };
      }
      if (method === 'PATCH' && emp) {
        Object.assign(emp, body);
        return emp;
      }
      return emp;
    }

    // Departments, Designations, Shifts, Holidays
    if (path === '/departments/list/') {
      if (method === 'POST') {
        const created = { id: DEPARTMENTS.length + 1, code: body?.code || 'NEW', name: body?.name || 'New Dept', head_name: 'Arjun Mehta', employee_count: 0 };
        DEPARTMENTS.push(created);
        return created;
      }
      return DEPARTMENTS;
    }
    if (path.startsWith('/departments/list/') && method === 'DELETE') {
      const id = Number(path.split('/')[3]);
      const idx = DEPARTMENTS.findIndex((d) => d.id === id);
      if (idx >= 0) DEPARTMENTS.splice(idx, 1);
      return { success: true };
    }
    if (path === '/departments/designations/') {
      if (method === 'POST') {
        const dept = DEPARTMENTS.find((d) => String(d.id) === String(body?.department)) || DEPARTMENTS[0];
        const created = { id: DESIGNATIONS.length + 1, title: body?.title || 'New Role', department: dept.id, department_name: dept.name, level: body?.level || 'L4' };
        DESIGNATIONS.push(created);
        return created;
      }
      return DESIGNATIONS;
    }
    if (path.startsWith('/departments/designations/') && method === 'DELETE') {
      const id = Number(path.split('/')[3]);
      const idx = DESIGNATIONS.findIndex((d) => d.id === id);
      if (idx >= 0) DESIGNATIONS.splice(idx, 1);
      return { success: true };
    }
    if (path === '/departments/shifts/') {
      if (method === 'POST') {
        const created = { id: SHIFTS.length + 1, ...body, employee_count: 0 };
        SHIFTS.push(created);
        return created;
      }
      return SHIFTS;
    }
    if (path === '/departments/holidays/') {
      if (method === 'POST') {
        const created = { id: HOLIDAYS.length + 1, ...body };
        HOLIDAYS.push(created);
        return created;
      }
      return HOLIDAYS;
    }
    if (path.startsWith('/departments/holidays/') && method === 'DELETE') {
      const id = Number(path.split('/')[3]);
      const idx = HOLIDAYS.findIndex((h) => h.id === id);
      if (idx >= 0) HOLIDAYS.splice(idx, 1);
      return { success: true };
    }

    // Leaves
    if (path === '/leaves/types/') {
      if (method === 'POST') {
        const created = { id: LEAVE_TYPES.length + 1, ...body };
        LEAVE_TYPES.push(created);
        return created;
      }
      return LEAVE_TYPES;
    }
    if (path === '/leaves/balances/') {
      return LEAVE_TYPES.map((t) => ({ leave_type_name: t.name, remaining_days: t.days_per_year, allocated_days: t.days_per_year }));
    }
    if (path === '/leaves/requests/') {
      if (method === 'POST') {
        const lt = LEAVE_TYPES.find((t) => String(t.id) === String(body?.leave_type)) || LEAVE_TYPES[0];
        const created = {
          id: LEAVE_REQUESTS.length + 1,
          employee: u.employee_id || 4,
          employee_code: u.employee_code || 'PEP-0004',
          employee_name: u.full_name,
          leave_type: lt.id,
          leave_type_name: lt.name,
          start_date: body?.start_date,
          end_date: body?.end_date,
          total_days: '1.0',
          reason: body?.reason || '',
          status: 'PENDING_MANAGER',
        };
        LEAVE_REQUESTS.unshift(created);
        return created;
      }
      let list = [...LEAVE_REQUESTS];
      if (params.get('status')) list = list.filter((l) => l.status === params.get('status'));
      return { results: list };
    }
    if (path.startsWith('/leaves/requests/')) {
      const id = Number(path.split('/')[3]);
      const req = LEAVE_REQUESTS.find((l) => l.id === id);
      if (req) {
        if (path.endsWith('/approve/')) req.status = 'APPROVED';
        else if (path.endsWith('/reject/')) req.status = 'REJECTED';
        else if (path.endsWith('/cancel/')) req.status = 'CANCELLED';
      }
      return { success: true };
    }

    // Attendance
    if (path === '/attendance/logs/today/') return { attendance: todayState };
    if (path === '/attendance/logs/check_in/') {
      todayState.checked_in = true;
      todayState.check_in = new Date().toISOString();
      todayState.status = 'PRESENT';
      return { success: true };
    }
    if (path === '/attendance/logs/check_out/') {
      todayState.checked_out = true;
      todayState.check_out = new Date().toISOString();
      todayState.working_hours = 8.5;
      return { success: true };
    }
    if (path === '/attendance/logs/toggle_break/') {
      todayState.on_break = !todayState.on_break;
      todayState.break_minutes += todayState.on_break ? 0 : 15;
      return { success: true };
    }
    if (path === '/attendance/logs/') {
      let list = [...ATTENDANCE_LOGS];
      if (params.get('status')) list = list.filter((a) => a.status === params.get('status'));
      if (params.get('date')) list = list.filter((a) => a.date === params.get('date'));
      return { results: list };
    }
    if (path === '/attendance/corrections/') {
      if (method === 'POST') {
        const created = { id: ATTENDANCE_CORRECTIONS.length + 1, employee_name: u.full_name, ...body, status: 'PENDING' };
        ATTENDANCE_CORRECTIONS.unshift(created);
        return created;
      }
      return { results: ATTENDANCE_CORRECTIONS };
    }
    if (path.startsWith('/attendance/corrections/') && path.endsWith('/review/')) {
      const id = Number(path.split('/')[3]);
      const corr = ATTENDANCE_CORRECTIONS.find((c) => c.id === id);
      if (corr) corr.status = body?.decision === 'APPROVE' ? 'APPROVED' : 'REJECTED';
      return { success: true };
    }

    // Payroll
    if (path === '/payroll/records/') return { results: PAYROLL_RECORDS };
    if (path === '/payroll/records/process_payroll/') {
      const month = Number(body?.month || 12);
      const year = Number(body?.year || 2026);
      EMPLOYEES.slice(0, 3).forEach((e) => {
        if (!PAYROLL_RECORDS.some((p) => p.employee === e.id && p.month === month && p.year === year)) {
          PAYROLL_RECORDS.unshift({
            id: PAYROLL_RECORDS.length + 1, month, year, employee: e.id,
            employee_code: e.employee_id, employee_name: e.full_name,
            gross_salary: 98000, total_deductions: 7400, net_salary: 90600, status: 'PROCESSED',
          });
        }
      });
      return { success: true, message: `Payroll processed for ${month}/${year}.` };
    }
    if (path.startsWith('/payroll/records/') && path.endsWith('/mark_paid/')) {
      const id = Number(path.split('/')[3]);
      const rec = PAYROLL_RECORDS.find((p) => p.id === id);
      if (rec) rec.status = 'PAID';
      return { success: true };
    }
    if (path.startsWith('/payroll/records/') && path.endsWith('/download_payslip/')) {
      const id = Number(path.split('/')[3]);
      const rec = PAYROLL_RECORDS.find((p) => p.id === id) || PAYROLL_RECORDS[0];
      const emp = EMPLOYEES.find((e) => e.id === rec.employee || e.employee_id === rec.employee_code) || null;
      const sal = SALARY_STRUCTURES.find((s) => s.employee === rec.employee) || null;
      const pdfBytes = buildPayslipPdf(rec, emp, sal);
      return { _demoDownload: true, content: pdfBytes, mimeType: 'application/pdf', filename: `payslip_${rec.employee_code}_${rec.month}_${rec.year}.pdf` };
    }
    if (path === '/payroll/structures/') {
      if (method === 'POST') {
        const emp = EMPLOYEES.find((e) => String(e.id) === String(body?.employee)) || EMPLOYEES[0];
        const created = { id: SALARY_STRUCTURES.length + 1, employee_name: emp.full_name, ...body };
        SALARY_STRUCTURES.unshift(created);
        return created;
      }
      return { results: SALARY_STRUCTURES };
    }

    // Performance
    if (path === '/performance/goals/') {
      if (method === 'POST') {
        const emp = EMPLOYEES.find((e) => String(e.id) === String(body?.employee)) || EMPLOYEES[0];
        const created = { id: PERFORMANCE_GOALS.length + 1, employee_name: emp.full_name, progress: 0, status: 'IN_PROGRESS', ...body };
        PERFORMANCE_GOALS.unshift(created);
        return created;
      }
      return { results: PERFORMANCE_GOALS };
    }
    if (path === '/performance/reviews/') {
      if (method === 'POST') {
        const emp = EMPLOYEES.find((e) => String(e.id) === String(body?.employee)) || EMPLOYEES[0];
        const created = { id: PERFORMANCE_REVIEWS.length + 1, employee_name: emp.full_name, reviewer_name: u.full_name, created_at: new Date().toISOString().slice(0, 10), ...body };
        PERFORMANCE_REVIEWS.unshift(created);
        return created;
      }
      return { results: PERFORMANCE_REVIEWS };
    }

    // Documents
    if (path === '/documents/') {
      if (method === 'POST') {
        const emp = EMPLOYEES.find((e) => String(e.id) === String(body?.employee)) || EMPLOYEES[0];
        const created = { id: DOCUMENTS.length + 1, employee: emp.id, employee_name: emp.full_name, title: body?.title || 'Uploaded Document', category: body?.category || 'OTHER', created_at: new Date().toISOString().slice(0, 10), expiry_date: body?.expiry_date || null };
        DOCUMENTS.unshift(created);
        return created;
      }
      const empFilter = params.get('employee');
      const list = empFilter ? DOCUMENTS.filter((d) => String(d.employee) === String(empFilter)) : DOCUMENTS;
      return { results: list };
    }
    if (path.startsWith('/documents/') && path.endsWith('/download/')) {
      const id = Number(path.split('/')[2]);
      const doc = DOCUMENTS.find((d) => d.id === id) || DOCUMENTS[0];
      const pdfBytes = buildSimplePdf('PEOPLY DOCUMENT', [
        `Title      : ${doc.title}`,
        `Employee   : ${doc.employee_name}`,
        `Category   : ${doc.category}`,
        `Uploaded   : ${doc.created_at}`,
        `Expiry     : ${doc.expiry_date || 'N/A'}`,
      ]);
      return {
        _demoDownload: true,
        content: pdfBytes,
        mimeType: 'application/pdf',
        filename: `${doc.title.replace(/\s+/g, '_')}.pdf`,
      };
    }
    if (path.startsWith('/documents/') && method === 'DELETE') {
      const id = Number(path.split('/')[2]);
      const idx = DOCUMENTS.findIndex((d) => d.id === id);
      if (idx >= 0) DOCUMENTS.splice(idx, 1);
      return { success: true };
    }

    // Notifications & Announcements
    if (path === '/notifications/items/') return { results: NOTIFICATIONS };
    if (path === '/notifications/items/mark_all_read/') {
      NOTIFICATIONS.forEach((n) => { n.is_read = true; });
      return { success: true };
    }
    if (path === '/notifications/announcements/') {
      if (method === 'POST') {
        const created = { id: ANNOUNCEMENTS.length + 1, created_at: new Date().toISOString().slice(0, 10), ...body };
        ANNOUNCEMENTS.unshift(created);
        return created;
      }
      return { results: ANNOUNCEMENTS };
    }

    // Reports
    if (path === '/reports/summary/') return buildReportSummary(params);
    if (path === '/reports/export/') {
      const rep = buildReportSummary(params);
      const fmt = params.get('export_format') || 'pdf';
      const repType = params.get('type') || 'report';
      if (fmt === 'pdf') {
        const lines = [
          rep.headers.join(' | '),
          '------------------------------------------------------------',
          ...rep.rows.slice(0, 30).map((r) => r.join(' | ')),
        ];
        return { _demoDownload: true, content: buildSimplePdf(rep.title, lines), mimeType: 'application/pdf', filename: `peoply_${repType}_report.pdf` };
      }
      const csv = [rep.headers.join(','), ...rep.rows.map((r) => r.map((c) => `"${String(c).replace(/"/g, '""')}"`).join(','))].join('\n');
      return { _demoDownload: true, content: csv, mimeType: 'text/csv;charset=utf-8', filename: `peoply_${repType}_report.csv` };
    }

    // Recruitment
    if (path === '/recruitment/jobs/') {
      if (method === 'POST') {
        const dept = DEPARTMENTS.find((d) => String(d.id) === String(body?.department)) || DEPARTMENTS[0];
        const created = {
          id: JOB_OPENINGS.length + 1,
          title: body?.title || 'New Opening',
          department: dept.id,
          department_name: dept.name,
          location: body?.location || 'Bengaluru / Hybrid',
          positions_count: Number(body?.positions_count) || 1,
          candidate_count: 0,
          status: 'OPEN',
        };
        JOB_OPENINGS.unshift(created);
        return created;
      }
      return { results: JOB_OPENINGS };
    }
    if (path === '/recruitment/candidates/') {
      if (method === 'POST') {
        const job = JOB_OPENINGS.find((j) => String(j.id) === String(body?.job_opening)) || JOB_OPENINGS[0];
        const created = {
          id: CANDIDATES.length + 1,
          full_name: body?.full_name || 'New Candidate',
          email: body?.email || 'candidate@example.com',
          job_opening: job.id,
          job_title: job.title,
          source: body?.source || 'Direct',
          stage: 'APPLIED',
        };
        CANDIDATES.unshift(created);
        job.candidate_count += 1;
        return created;
      }
      return { results: CANDIDATES };
    }
    if (path.startsWith('/recruitment/candidates/')) {
      const id = Number(path.split('/')[3]);
      const cand = CANDIDATES.find((c) => c.id === id);
      if (path.endsWith('/convert_to_employee/') && cand) {
        cand.stage = 'CONVERTED';
        return { success: true, employee_code: `PEP-${String(EMPLOYEES.length + 1).padStart(4, '0')}` };
      }
      if (method === 'PATCH' && cand && body?.stage) {
        cand.stage = body.stage;
        return cand;
      }
    }

    return { success: true, results: [] };
  }

  return { handle };
})();
