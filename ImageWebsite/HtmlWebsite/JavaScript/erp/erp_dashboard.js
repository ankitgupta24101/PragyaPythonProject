document.addEventListener('DOMContentLoaded', () => {
    let redrawAllCharts = () => { };

    /* =========================================================
1. LOCAL VECTOR ICON LIBRARY (Zero External CDN)
       ========================================================= */
    const SVG_ICONS = {
        gear: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9c.26.6.85 1 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>',
        home: '<path d="M3 10.5L12 3l9 7.5"/><path d="M5 9.5V20a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V9.5"/><path d="M9 21v-6h6v6"/>',
        user: '<circle cx="12" cy="8" r="4"/><path d="M4 20c1.5-4 5-6 8-6s6.5 2 8 6"/>',
        'user-check': '<circle cx="9" cy="8" r="4"/><path d="M2 20c1.5-3.5 4.2-5 7-5s5.5 1.5 7 5"/><path d="M16 11l2 2 4-4"/>',
        users: '<circle cx="9" cy="8" r="3.5"/><path d="M2 20c1.2-3.5 4-5 7-5s5.8 1.5 7 5"/><circle cx="17" cy="9" r="2.8"/><path d="M16 15.3c2.3.5 4.5 1.9 5.5 4.7"/>',
        clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
        tasks: '<path d="M9 6h11M9 12h11M9 18h11"/><path d="M4 6l1 1 2-2M4 12l1 1 2-2M4 18l1 1 2-2"/>',
        calendar: '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M8 2v4M16 2v4M3 10h18"/>',
        receipt: '<path d="M6 2h12v20l-3-2-3 2-3-2-3 2V2z"/><path d="M9 8h6M9 12h6M9 16h4"/>',
        award: '<circle cx="12" cy="8" r="5"/><path d="M8.5 13L7 21l5-2.5L17 21l-1.5-8"/>',
        factory: '<path d="M3 21h18V9l-5 4V9l-5 4V4H3v17z"/><path d="M7 17h2M11 17h2M15 17h2"/>',
        boxes: '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9L12 3z"/><path d="M12 12l8-4.5M12 12v9M12 12L4 7.5"/>',
        cart: '<circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l2.4 12.2a1 1 0 0 0 1 .8h9.8a1 1 0 0 0 1-.8L21 7H6"/>',
        tag: '<path d="M20.5 13.5l-7 7a2 2 0 0 1-2.8 0L3 12.8V3h9.8l7.7 7.7a2 2 0 0 1 0 2.8z"/><circle cx="7.5" cy="7.5" r="1.5"/>',
        shield: '<path d="M12 3l8 3v6c0 5-3.5 8.2-8 9.5C7.5 20.2 4 17 4 12V6l8-3z"/><path d="M9 12l2 2 4-4"/>',
        wrench: '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4l-5.6 5.6a2 2 0 1 0 2.8 2.8l5.6-5.6a4 4 0 0 0 5.4-5.4l-2.3 2.3-2.8-2.8 2.3-2.3z"/>',
        gauge: '<circle cx="12" cy="12" r="9"/><path d="M12 12l3.5-3.5"/><path d="M8 16.5h8"/><circle cx="12" cy="12" r="1.5"/>',
        wallet: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M16 12h5"/>',
        'bar-chart': '<path d="M4 20h16"/><rect x="6" y="11" width="3" height="6" rx="1"/><rect x="11" y="7" width="3" height="10" rx="1"/><rect x="16" y="4" width="3" height="13" rx="1"/>',
        handshake: '<path d="M8 11l3 3a2 2 0 0 0 2.8 0l4.2-4.2"/><path d="M3 12l4-4 4 2 4-2 6 4-4 6-5 2-5-2-4-6z"/>',
        workflow: '<rect x="3" y="3" width="6" height="6" rx="1"/><rect x="15" y="3" width="6" height="6" rx="1"/><rect x="9" y="15" width="6" height="6" rx="1"/><path d="M6 9v3h12V9M12 12v3"/>',
        sliders: '<path d="M4 6h16M4 12h16M4 18h16"/><circle cx="9" cy="6" r="2"/><circle cx="15" cy="12" r="2"/><circle cx="10" cy="18" r="2"/>',
        repeat: '<path d="M17 2l4 4-4 4"/><path d="M3 11V9a3 3 0 0 1 3-3h15"/><path d="M7 22l-4-4 4-4"/><path d="M21 13v2a3 3 0 0 1-3 3H3"/>',
        logout: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="M16 17l5-5-5-5M21 12H9"/>',
        menu: '<path d="M3 6h18M3 12h18M3 18h18"/>',
        close: '<path d="M18 6L6 18M6 6l12 12"/>',
        'chevrons-left': '<path d="M11 17l-5-5 5-5M18 17l-5-5 5-5"/>',
        'chevron-right': '<path d="M9 18l6-6-6-6"/>',
        search: '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.35-4.35"/>',
        bell: '<path d="M18 8a6 6 0 1 0-12 0c0 7-3 8-3 8h18s-3-1-3-8"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/>',
        expand: '<path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/>',
        'arrow-up': '<path d="M12 19V5M5 12l7-7 7 7"/>',
        check: '<path d="M20 6L9 17l-5-5"/>',
        'check-circle': '<circle cx="12" cy="12" r="9"/><path d="M9 12l2 2 4-4"/>',
        flame: '<path d="M12 2c2 4 6 6 6 11a6 6 0 1 1-12 0c0-3 2-5.5 3-7 0 2 1.5 3 2.5 2.5C11 6.5 11.5 4 12 2z"/>',
        alert: '<path d="M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>',
        warning: '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>',
        info: '<circle cx="12" cy="12" r="9"/><path d="M12 16v-4M12 8h.01"/>',
        bulb: '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5V16h8v-2.5A6 6 0 0 0 12 3z"/>',
        line: '<path d="M3 17l6-6 4 4 8-8"/><path d="M17 7h4v4"/>',
        brain: '<path d="M9.5 4a3.5 3.5 0 0 0-3.5 3.5c0 .4.1.8.2 1.1A3.5 3.5 0 0 0 5 14.5 3.5 3.5 0 0 0 8.5 18H12V4H9.5z"/><path d="M14.5 4A3.5 3.5 0 0 1 18 7.5c0 .4-.1.8-.2 1.1A3.5 3.5 0 0 1 19 14.5a3.5 3.5 0 0 1-3.5 3.5H12V4h2.5z"/>',
        pie: '<path d="M21 12A9 9 0 1 1 12 3v9h9z"/><path d="M15 3.5A9 9 0 0 1 20.5 9H15V3.5z"/>',
        chip: '<rect x="7" y="7" width="10" height="10" rx="2"/><path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3"/>',
        mobile: '<rect x="6" y="2" width="12" height="20" rx="2"/><path d="M11 18h2"/>',
    };

    // Map existing FontAwesome class names from views.py to local SVG icons
    const ICON_ALIAS = {
        'fa-chart-line': 'line',
        'fa-brain': 'brain',
        'fa-screwdriver-wrench': 'wrench',
        'fa-diagram-project': 'workflow',
        'fa-industry': 'factory',
        'fa-chart-pie': 'pie',
        'fa-microchip': 'chip',
        'fa-mobile-screen': 'mobile',
    };

    document.querySelectorAll('.erp-icon[data-icon]').forEach((el) => {
        const raw = el.getAttribute('data-icon');
        const key = ICON_ALIAS[raw] || raw;
        const path = SVG_ICONS[key] || SVG_ICONS.gear;
        el.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true">${path}</svg>`;
    });

    /* =========================================================
2. HERO BACKGROUND & PROGRESS BARS (Zero Inline Styles)
       ========================================================= */
    const hero = document.querySelector('.erp-hero[data-bg]');
    if (hero) {
        const bgUrl = hero.getAttribute('data-bg');
        hero.style.backgroundImage = `url("${bgUrl}")`;
    }

    requestAnimationFrame(() => {
        document.querySelectorAll('.progress-fill[data-progress]').forEach((bar) => {
            const pct = Math.min(100, Math.max(0, Number(bar.getAttribute('data-progress')) || 0));
            bar.style.width = `${pct}%`;
        });
    });

    /* =========================================================
3. RESPONSIVE SIDEBAR (Full-Height Sync + Collapse + Drawer)
       ========================================================= */
    const root = document.getElementById('erpRoot');
    const sidebar = document.getElementById('erpSidebar');
    const overlay = document.getElementById('erpOverlay');
    const sidebarToggle = document.getElementById('sidebarToggle');
    const sidebarCloseBtn = document.getElementById('sidebarCloseBtn');
    const sidebarCollapseBtn = document.getElementById('sidebarCollapseBtn');

    if (localStorage.getItem('erpSidebarCollapsed') === 'true' && window.innerWidth > 1024) {
        sidebar?.classList.add('collapsed');
    }

    const syncSidebarBounds = () => {
        if (!sidebar) return;

        // Detect any CSS zoom/scale inherited from master.html
        const rawScale = sidebar.offsetWidth
            ? sidebar.getBoundingClientRect().width / sidebar.offsetWidth
            : 1;
        const scale = Math.abs(rawScale - 1) < 0.01 ? 1 : rawScale;

        // Mobile / Tablet full-screen drawer
        if (window.innerWidth <= 1024) {
            sidebar.style.top = '0px';
            sidebar.style.bottom = 'auto';
            sidebar.style.height = `${Math.ceil(window.innerHeight / scale)}px`;
            return;
        }

        // Measure the true bottom edge of the Cognilume top header
        let navBottom = 0;
        document.querySelectorAll('header, nav, .navbar, .header').forEach((el) => {
            if (root?.contains(el) || el.offsetHeight <= 0) return;
            const r = el.getBoundingClientRect();
            if (r.top <= 20 && r.bottom > 0 && r.bottom < window.innerHeight * 0.4) {
                navBottom = Math.max(navBottom, Math.ceil(r.bottom));
            }
        });

        // Measure the true top edge of the Cognilume bottom footer
        let footTop = window.innerHeight;
        document.querySelectorAll('footer, .footer, .site-footer').forEach((el) => {
            if (root?.contains(el) || el.offsetHeight <= 0) return;
            const r = el.getBoundingClientRect();
            if (r.top >= window.innerHeight * 0.5 && r.top < window.innerHeight) {
                footTop = Math.min(footTop, Math.floor(r.top));
            }
        });

        const targetHeight = Math.max(200, footTop - navBottom);
        sidebar.style.top = `${navBottom / scale}px`;
        sidebar.style.bottom = 'auto';
        sidebar.style.height = `${targetHeight / scale}px`;
    };

    syncSidebarBounds();
    window.addEventListener('load', syncSidebarBounds);
    window.addEventListener('resize', syncSidebarBounds);
    window.addEventListener('scroll', syncSidebarBounds, { passive: true });
    setTimeout(syncSidebarBounds, 150);

    const closeMobileSidebar = () => {
        sidebar?.classList.remove('open');
        overlay?.classList.remove('active');
        document.body.style.overflow = '';
    };

    sidebarToggle?.addEventListener('click', () => {
        sidebar?.classList.remove('collapsed');
        sidebar?.classList.add('open');
        overlay?.classList.add('active');
        document.body.style.overflow = 'hidden';
    });

    sidebarCloseBtn?.addEventListener('click', closeMobileSidebar);
    overlay?.addEventListener('click', closeMobileSidebar);

    window.addEventListener('resize', () => {
        if (window.innerWidth > 1024) closeMobileSidebar();
    });

    sidebarCollapseBtn?.addEventListener('click', () => {
        const collapsed = sidebar?.classList.toggle('collapsed');
        localStorage.setItem('erpSidebarCollapsed', collapsed ? 'true' : 'false');
        setTimeout(redrawAllCharts, 280);
    });

    // Hover tooltips for collapsed rail mode + auto-close mobile drawer on link tap
    document.querySelectorAll('#erpNavList .erp-nav-item').forEach((link) => {
        const label = link.getAttribute('data-label');
        if (label && !link.getAttribute('title')) {
            link.setAttribute('title', label);
        }
        link.addEventListener('click', () => {
            if (window.innerWidth <= 1024) closeMobileSidebar();
        });
    });

    /* =========================================================
4. GLOBAL SEARCH (Ctrl + K + Live Sidebar/Table Filter)
       ========================================================= */
    const searchInput = document.getElementById('erpGlobalSearch');
    document.addEventListener('keydown', (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
            e.preventDefault();
            searchInput?.focus();
        } else if (e.key === 'Escape') {
            closeMobileSidebar();
            searchInput?.blur();
        }
    });

    searchInput?.addEventListener('input', (e) => {
        const q = e.target.value.trim().toLowerCase();
        document.querySelectorAll('#erpNavList .erp-nav-item').forEach((link) => {
            const label = (link.getAttribute('data-label') || link.textContent).toLowerCase();
            link.classList.toggle('filtered-out', Boolean(q) && !label.includes(q));
        });
        if (!document.getElementById('erpStatusFilters')) {
            document.querySelectorAll('#erpModuleTable tbody tr').forEach((row) => {
                row.style.display = !q || row.textContent.toLowerCase().includes(q) ? '' : 'none';
            });
        }
    });

    /* =========================================================
5. FULLSCREEN, NOTIFICATIONS, ROLE TOGGLE & COMING SOON TOAST
       ========================================================= */
    document.getElementById('fullscreenBtn')?.addEventListener('click', () => {
        if (!document.fullscreenElement) {
            document.documentElement.requestFullscreen().catch(() => { });
        } else {
            document.exitFullscreen().catch(() => { });
        }
    });

    document.getElementById('notifBtn')?.addEventListener('click', () => {
        document.getElementById('alerts')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    });

    const roleToggleBtn = document.getElementById('roleToggleBtn');
    const applyRoleView = (role) => {
        const activeRole = role === 'employee' ? 'employee' : 'manager';
        const isManagerView = activeRole === 'manager';

        if (sidebar) {
            sidebar.dataset.activeRole = activeRole;
        }

        document.querySelectorAll('[data-role-group="manager"]').forEach((group) => {
            group.classList.toggle('hidden-group', !isManagerView);
        });
        document.querySelectorAll('[data-role-group="employee"]').forEach((group) => {
            group.classList.toggle('hidden-group', isManagerView);
        });

        document.getElementById('managerInsightsCard')?.classList.toggle('dimmed-card', !isManagerView);

        const label = roleToggleBtn?.querySelector('.nav-text');
        if (label) {
            label.textContent = isManagerView ? 'Switch to Employee View' : 'Switch to Manager View';
        }

        localStorage.setItem('erpActiveRole', activeRole);
    };

    // Initialize saved view (defaults to manager, hiding Employee Portal)
    applyRoleView(localStorage.getItem('erpActiveRole') || 'manager');

    roleToggleBtn?.addEventListener('click', () => {
        const currentRole = sidebar?.dataset.activeRole === 'employee' ? 'employee' : 'manager';
        applyRoleView(currentRole === 'manager' ? 'employee' : 'manager');
    });

    // Coming Soon toast (blocks home redirect on placeholder links)
    const comingSoonToast = document.getElementById('erpComingSoonToast');
    const comingSoonText = document.getElementById('erpComingSoonText');
    let toastTimer = null;

    const showComingSoonToast = (moduleName) => {
        if (!comingSoonToast || !comingSoonText) return;
        comingSoonText.textContent = moduleName ? `${moduleName} — Coming Soon!` : 'Coming Soon!';
        comingSoonToast.classList.add('show');
        clearTimeout(toastTimer);
        toastTimer = setTimeout(() => {
            comingSoonToast.classList.remove('show');
        }, 3000);
    };

    document.querySelectorAll('#erpSidebar a[data-coming-soon], #erpSidebar a[href="/"]').forEach((link) => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const label =
                link.getAttribute('data-coming-soon') ||
                link.getAttribute('data-label') ||
                link.textContent.trim();
            showComingSoonToast(label);
        });
    });

    /* =========================================================
6. LOCAL HIGH-DPI CANVAS CHARTS (Zero Fake Fallbacks)
       ========================================================= */
    const dataEl = document.getElementById('erp-chart-data');
    if (!dataEl) return;
    const chartData = JSON.parse(dataEl.textContent);

    const setupCanvas = (canvas) => {
        const rect = canvas.parentElement.getBoundingClientRect();
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        const width = Math.max(100, Math.floor(rect.width));
        const height = Math.max(60, Math.floor(rect.height));
        canvas.width = width * dpr;
        canvas.height = height * dpr;
        const ctx = canvas.getContext('2d');
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        return { ctx, width, height };
    };

    const drawEmptyCanvas = (ctx, width, height, text = 'No data available') => {
        ctx.clearRect(0, 0, width, height);
        ctx.font = '12px Poppins, sans-serif';
        ctx.fillStyle = '#64748b';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(text, width / 2, height / 2);
        ctx.textBaseline = 'alphabetic';
    };

    /* --- A. Production Analytics Line Chart --- */
    const prodCanvas = document.getElementById('productionChart');
    const prodTooltip = document.getElementById('productionTooltip');
    let prodState = { ...chartData.production };
    let prodPoints = [];

    const drawProductionChart = () => {
        if (!prodCanvas) return;
        const { ctx, width, height } = setupCanvas(prodCanvas);
        const allVals = [...(prodState.target || []), ...(prodState.actual || [])];
        const peak = Math.max(...allVals, 0);

        if (!allVals.length || peak === 0) {
            prodPoints = [];
            drawEmptyCanvas(ctx, width, height, 'No production data for this period');
            return;
        }

        const pad = { top: 14, right: 16, bottom: 28, left: 42 };
        const w = width - pad.left - pad.right;
        const h = height - pad.top - pad.bottom;
        const maxVal = peak * 1.15;
        const labels = prodState.labels;
        const stepX = labels.length > 1 ? w / (labels.length - 1) : w;

        ctx.clearRect(0, 0, width, height);
        ctx.font = '11px Poppins, sans-serif';
        ctx.fillStyle = '#94a3b8';
        ctx.strokeStyle = 'rgba(148, 163, 184, 0.12)';
        ctx.lineWidth = 1;

        for (let i = 0; i <= 4; i++) {
            const y = pad.top + (h / 4) * i;
            const val = Math.round(maxVal - (maxVal / 4) * i);
            ctx.beginPath();
            ctx.moveTo(pad.left, y);
            ctx.lineTo(width - pad.right, y);
            ctx.stroke();
            ctx.textAlign = 'right';
            ctx.fillText(val >= 1000 ? `${(val / 1000).toFixed(1)}K` : `${val}`, pad.left - 8, y + 4);
        }

        ctx.textAlign = 'center';
        labels.forEach((lbl, i) => ctx.fillText(lbl, pad.left + i * stepX, height - 8));

        const getY = (val) => pad.top + h - (val / maxVal) * h;

        const grad = ctx.createLinearGradient(0, pad.top, 0, pad.top + h);
        grad.addColorStop(0, 'rgba(0, 210, 255, 0.28)');
        grad.addColorStop(1, 'rgba(0, 210, 255, 0.0)');

        ctx.beginPath();
        prodState.actual.forEach((v, i) => {
            const x = pad.left + i * stepX;
            const y = getY(v);
            i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
        });
        ctx.lineTo(pad.left + (labels.length - 1) * stepX, pad.top + h);
        ctx.lineTo(pad.left, pad.top + h);
        ctx.closePath();
        ctx.fillStyle = grad;
        ctx.fill();

        ctx.save();
        ctx.setLineDash([5, 5]);
        ctx.strokeStyle = '#8b5cf6';
        ctx.lineWidth = 2;
        ctx.beginPath();
        prodState.target.forEach((v, i) => {
            const x = pad.left + i * stepX;
            const y = getY(v);
            i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
        });
        ctx.stroke();
        ctx.restore();

        ctx.strokeStyle = '#00d2ff';
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        prodPoints = [];
        prodState.actual.forEach((v, i) => {
            const x = pad.left + i * stepX;
            const y = getY(v);
            prodPoints.push({ x, y, label: labels[i], actual: v, target: prodState.target[i] });
            i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
        });
        ctx.stroke();

        prodPoints.forEach((pt) => {
            ctx.beginPath();
            ctx.arc(pt.x, pt.y, 4, 0, Math.PI * 2);
            ctx.fillStyle = '#030613';
            ctx.fill();
            ctx.lineWidth = 2;
            ctx.strokeStyle = '#00d2ff';
            ctx.stroke();
        });
    };

    prodCanvas?.addEventListener('mousemove', (e) => {
        if (!prodPoints.length || !prodTooltip) return;
        const rect = prodCanvas.getBoundingClientRect();
        const mx = e.clientX - rect.left;
        const nearest = prodPoints.reduce((a, b) => (Math.abs(b.x - mx) < Math.abs(a.x - mx) ? b : a));
        prodTooltip.innerHTML = `<strong>${nearest.label}</strong><br>Actual: ${nearest.actual.toLocaleString()}<br>Target: ${nearest.target.toLocaleString()}`;
        prodTooltip.style.left = `${nearest.x}px`;
        prodTooltip.style.top = `${nearest.y}px`;
        prodTooltip.classList.add('visible');
    });

    prodCanvas?.addEventListener('mouseleave', () => prodTooltip?.classList.remove('visible'));

    document.getElementById('analyticsPeriod')?.addEventListener('change', async (e) => {
        try {
            const resp = await fetch(`/erp-dashboard/api/analytics/?period=${e.target.value}`);
            if (!resp.ok) return;
            prodState = await resp.json();
            drawProductionChart();
        } catch (err) {
            console.error('Analytics refresh error:', err);
        }
    });

    /* --- B. Inventory Donut Chart --- */
    const invCanvas = document.getElementById('inventoryChart');
    const invTooltip = document.getElementById('inventoryTooltip');
    const invColors = ['#00d2ff', '#8b5cf6', '#f59e0b'];
    let invSlices = [];

    const drawInventoryChart = () => {
        if (!invCanvas) return;
        const { ctx, width, height } = setupCanvas(invCanvas);
        const values = chartData.inventory.values || [];
        const labels = chartData.inventory.labels || [];
        const total = values.reduce((a, b) => a + b, 0);

        if (total <= 0) {
            invSlices = [];
            ctx.clearRect(0, 0, width, height);
            return;
        }

        const cx = width / 2;
        const cy = height / 2;
        const outerR = Math.min(cx, cy) - 4;
        const innerR = outerR * 0.7;

        ctx.clearRect(0, 0, width, height);
        invSlices = [];
        let startAngle = -Math.PI / 2;

        values.forEach((val, idx) => {
            if (val <= 0) return;
            const sliceAngle = (val / total) * Math.PI * 2;
            const endAngle = startAngle + sliceAngle;
            ctx.beginPath();
            ctx.arc(cx, cy, outerR, startAngle, endAngle);
            ctx.arc(cx, cy, innerR, endAngle, startAngle, true);
            ctx.closePath();
            ctx.fillStyle = invColors[idx % invColors.length];
            ctx.fill();

            invSlices.push({ startAngle, endAngle, label: labels[idx], value: val, cx, cy, outerR, innerR });
            startAngle = endAngle;
        });
    };

    invCanvas?.addEventListener('mousemove', (e) => {
        if (!invSlices.length || !invTooltip) return;
        const rect = invCanvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        const { cx, cy, outerR, innerR } = invSlices[0];
        const dist = Math.hypot(x - cx, y - cy);
        if (dist < innerR || dist > outerR) {
            invTooltip.classList.remove('visible');
            return;
        }
        let angle = Math.atan2(y - cy, x - cx);
        if (angle < -Math.PI / 2) angle += Math.PI * 2;
        const hit = invSlices.find((s) => angle >= s.startAngle && angle <= s.endAngle);
        if (hit) {
            invTooltip.innerHTML = `<strong>${hit.label}</strong>: ${hit.value}%`;
            invTooltip.style.left = `${x}px`;
            invTooltip.style.top = `${y}px`;
            invTooltip.classList.add('visible');
        }
    });

    invCanvas?.addEventListener('mouseleave', () => invTooltip?.classList.remove('visible'));

    /* --- C. Sales Performance Bar Chart --- */
    const salesCanvas = document.getElementById('salesChart');
    const salesTooltip = document.getElementById('salesTooltip');
    let activeSalesKey = 'current';
    let salesBars = [];

    const drawSalesChart = () => {
        if (!salesCanvas) return;
        const { ctx, width, height } = setupCanvas(salesCanvas);
        const values = chartData.sales[activeSalesKey] || [];
        const labels = chartData.sales.labels || [];
        const peak = Math.max(...values, 0);

        if (!values.length || peak === 0) {
            salesBars = [];
            drawEmptyCanvas(ctx, width, height, 'No sales recorded for this year');
            return;
        }

        const isTight = (width - 46) / labels.length < 28;
        const pad = { top: 12, right: 10, bottom: isTight ? 34 : 26, left: 36 };
        const w = width - pad.left - pad.right;
        const h = height - pad.top - pad.bottom;
        const maxVal = peak * 1.15;

        ctx.clearRect(0, 0, width, height);
        ctx.font = '10px Poppins, sans-serif';
        ctx.fillStyle = '#94a3b8';
        ctx.strokeStyle = 'rgba(148, 163, 184, 0.12)';
        ctx.lineWidth = 1;

        for (let i = 0; i <= 3; i++) {
            const y = pad.top + (h / 3) * i;
            const val = (maxVal - (maxVal / 3) * i).toFixed(maxVal < 10 ? 1 : 0);
            ctx.beginPath();
            ctx.moveTo(pad.left, y);
            ctx.lineTo(width - pad.right, y);
            ctx.stroke();
            ctx.textAlign = 'right';
            ctx.fillText(`${val}L`, pad.left - 6, y + 4);
        }

        const slot = w / labels.length;
        const barW = Math.min(20, slot * 0.55);
        salesBars = [];

        values.forEach((v, i) => {
            const barH = (v / maxVal) * h;
            const x = pad.left + i * slot + (slot - barW) / 2;
            const y = pad.top + h - barH;
            if (barH > 0) {
                const grad = ctx.createLinearGradient(0, y, 0, pad.top + h);
                grad.addColorStop(0, '#00d2ff');
                grad.addColorStop(1, '#2563eb');
                const r = Math.min(5, barW / 2, barH);
                ctx.beginPath();
                ctx.moveTo(x, pad.top + h);
                ctx.lineTo(x, y + r);
                ctx.quadraticCurveTo(x, y, x + r, y);
                ctx.lineTo(x + barW - r, y);
                ctx.quadraticCurveTo(x + barW, y, x + barW, y + r);
                ctx.lineTo(x + barW, pad.top + h);
                ctx.closePath();
                ctx.fillStyle = grad;
                ctx.fill();
            }

            ctx.save();
            ctx.fillStyle = '#94a3b8';
            if (isTight) {
                ctx.font = '9px Poppins, sans-serif';
                ctx.translate(x + barW / 2 + 2, pad.top + h + 7);
                ctx.rotate(-Math.PI / 3.6);
                ctx.textAlign = 'right';
                ctx.textBaseline = 'middle';
                ctx.fillText(labels[i], 0, 0);
            } else {
                ctx.font = '10px Poppins, sans-serif';
                ctx.textAlign = 'center';
                ctx.fillText(labels[i], x + barW / 2, height - 8);
            }
            ctx.restore();

            salesBars.push({ x, y, w: barW, h: barH, label: labels[i], value: v });
        });
    };

    salesCanvas?.addEventListener('mousemove', (e) => {
        if (!salesBars.length || !salesTooltip) return;
        const rect = salesCanvas.getBoundingClientRect();
        const mx = e.clientX - rect.left;
        const hit = salesBars.find((b) => mx >= b.x - 5 && mx <= b.x + b.w + 5);
        if (hit) {
            salesTooltip.innerHTML = `<strong>${hit.label}</strong>: ₹ ${hit.value} L`;
            salesTooltip.style.left = `${hit.x + hit.w / 2}px`;
            salesTooltip.style.top = `${Math.max(18, hit.y)}px`;
            salesTooltip.classList.add('visible');
        } else {
            salesTooltip.classList.remove('visible');
        }
    });

    salesCanvas?.addEventListener('mouseleave', () => salesTooltip?.classList.remove('visible'));

    document.getElementById('salesPeriod')?.addEventListener('change', (e) => {
        activeSalesKey = e.target.value;
        drawSalesChart();
    });

    /* --- D. Financial Summary Sparkline --- */
    const finCanvas = document.getElementById('financeChart');
    const finTooltip = document.getElementById('financeTooltip');
    let activeFinKey = 'month';
    let finPoints = [];

    const drawFinanceChart = () => {
        if (!finCanvas) return;
        const { ctx, width, height } = setupCanvas(finCanvas);
        const vals = (chartData.finance && chartData.finance[activeFinKey]) || [];

        if (!vals.length) {
            finPoints = [];
            drawEmptyCanvas(ctx, width, height, 'No financial records');
            return;
        }

        const pad = 8;
        const minVal = Math.min(...vals);
        const maxVal = Math.max(...vals);
        const span = maxVal - minVal || 1;
        const stepX = vals.length > 1 ? (width - pad * 2) / (vals.length - 1) : 0;

        ctx.clearRect(0, 0, width, height);
        finPoints = vals.map((v, i) => ({
            x: vals.length > 1 ? pad + i * stepX : width / 2,
            y: height - pad - ((v - minVal) / span) * (height - pad * 2),
            value: v,
            step: i + 1,
        }));

        if (finPoints.length === 1) {
            ctx.beginPath();
            ctx.arc(finPoints[0].x, finPoints[0].y, 4, 0, Math.PI * 2);
            ctx.fillStyle = '#00e676';
            ctx.fill();
            return;
        }

        const grad = ctx.createLinearGradient(0, 0, 0, height);
        grad.addColorStop(0, 'rgba(0, 230, 118, 0.28)');
        grad.addColorStop(1, 'rgba(0, 230, 118, 0.0)');

        ctx.beginPath();
        finPoints.forEach((p, i) => (i === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y)));
        ctx.lineTo(finPoints[finPoints.length - 1].x, height);
        ctx.lineTo(finPoints[0].x, height);
        ctx.closePath();
        ctx.fillStyle = grad;
        ctx.fill();

        ctx.beginPath();
        finPoints.forEach((p, i) => (i === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y)));
        ctx.strokeStyle = '#00e676';
        ctx.lineWidth = 2.2;
        ctx.stroke();
    };

    finCanvas?.addEventListener('mousemove', (e) => {
        if (!finPoints.length || !finTooltip) return;
        const rect = finCanvas.getBoundingClientRect();
        const mx = e.clientX - rect.left;
        const nearest = finPoints.reduce((a, b) => (Math.abs(b.x - mx) < Math.abs(a.x - mx) ? b : a));
        finTooltip.innerHTML = `Entry ${nearest.step}: <strong>₹ ${nearest.value} L</strong>`;
        finTooltip.style.left = `${nearest.x}px`;
        finTooltip.style.top = `${nearest.y}px`;
        finTooltip.classList.add('visible');
    });

    finCanvas?.addEventListener('mouseleave', () => finTooltip?.classList.remove('visible'));

    document.getElementById('financePeriod')?.addEventListener('change', (e) => {
        activeFinKey = e.target.value;
        drawFinanceChart();
    });

    /* --- Redraw all charts on initial load & viewport resize --- */
    redrawAllCharts = () => {
        drawProductionChart();
        drawInventoryChart();
        drawSalesChart();
        drawFinanceChart();
    };

    redrawAllCharts();

    let resizeTimer = null;
    window.addEventListener('resize', () => {
        clearTimeout(resizeTimer);
        resizeTimer = setTimeout(redrawAllCharts, 120);
    });
});