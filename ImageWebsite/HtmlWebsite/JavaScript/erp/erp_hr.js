document.addEventListener('DOMContentLoaded', () => {
    /* Fallback SVGs if briefcase / users keys aren't in erp_dashboard.js */
    const fallbackIcons = {
        briefcase: '<svg viewBox="0 0 24 24"><rect x="2" y="7" width="20" height="14" rx="2" ry="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/></svg>',
        users: '<svg viewBox="0 0 24 24"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    };
    Object.entries(fallbackIcons).forEach(([key, svg]) => {
        document.querySelectorAll(`.erp-icon[data-icon="${key}"]`).forEach((el) => {
            if (!el.querySelector('svg')) el.innerHTML = svg;
        });
    });

    const tableBody = document.querySelector('#erpModuleTable tbody');
    const allRows = tableBody ? Array.from(tableBody.querySelectorAll('tr.emp-row')) : [];
    const deptCards = Array.from(document.querySelectorAll('#hrDeptGrid .hr-dept-card'));

    const tabButtons = document.querySelectorAll('.hr-tab-btn');
    const employeesSection = document.getElementById('hrEmployeesSection');
    const deptsSection = document.getElementById('hrDeptsSection');
    const employeesToolbar = document.getElementById('hrEmployeesToolbar');

    const filterBar = document.getElementById('erpDeptFilters');
    const statusFilter = document.getElementById('hrStatusFilter');
    const sortSelect = document.getElementById('hrSortSelect');
    const searchInput = document.getElementById('erpGlobalSearch');
    const recordCountBadge = document.getElementById('erpRecordCount');
    const noMatchesBox = document.getElementById('hrNoMatches');
    const deptNoMatchesBox = document.getElementById('hrDeptNoMatches');
    const resetBtn = document.getElementById('hrResetFilters');

    let activeTab = 'employees';
    let activeDept = 'ALL';

    /* 1. Animate Mix Bar & Initial Progress Bars */
    requestAnimationFrame(() => {
        document.querySelectorAll('.hr-mix-seg[data-width]').forEach((seg) => {
            const pct = Math.max(0, Math.min(100, Number(seg.dataset.width) || 0));
            seg.style.width = `${pct}%`;
        });
        employeesSection?.querySelectorAll('.progress-fill[data-progress]').forEach((bar) => {
            bar.style.width = `${Math.max(0, Math.min(100, Number(bar.dataset.progress) || 0))}%`;
        });
    });

    /* 2. Tab Switching (Employees <-> Departments) */
    const switchTab = (tabName) => {
        activeTab = tabName === 'departments' ? 'departments' : 'employees';
        const isEmployees = activeTab === 'employees';

        tabButtons.forEach((btn) => {
            const isActive = btn.dataset.tab === activeTab;
            btn.classList.toggle('active', isActive);
            btn.setAttribute('aria-selected', String(isActive));
        });

        if (employeesSection) employeesSection.hidden = !isEmployees;
        if (employeesToolbar) employeesToolbar.hidden = !isEmployees;
        if (deptsSection) deptsSection.hidden = isEmployees;

        if (isEmployees) {
            applyEmployeesView();
        } else {
            applyDeptsView();
            requestAnimationFrame(() => {
                deptsSection?.querySelectorAll('.progress-fill[data-progress]').forEach((bar) => {
                    bar.style.width = `${Math.max(0, Math.min(100, Number(bar.dataset.progress) || 0))}%`;
                });
            });
        }
    };

    tabButtons.forEach((btn) => {
        btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });

    /* 3. Employees Filter + Sort Engine */
    const applyEmployeesView = () => {
        if (!tableBody) return;
        const query = (searchInput?.value || '').trim().toLowerCase();
        const selectedStatus = statusFilter?.value || 'ALL';
        const sortBy = sortSelect?.value || 'default';

        const sorted = [...allRows].sort((a, b) => {
            if (sortBy === 'salary_desc') return Number(b.dataset.salary) - Number(a.dataset.salary);
            if (sortBy === 'salary_asc') return Number(a.dataset.salary) - Number(b.dataset.salary);
            if (sortBy === 'attendance_desc') return Number(b.dataset.attendance) - Number(a.dataset.attendance);
            if (sortBy === 'name_asc') return (a.dataset.name || '').localeCompare(b.dataset.name || '');
            if (sortBy === 'code_asc') return (a.dataset.code || '').localeCompare(b.dataset.code || '');
            return Number(a.dataset.index) - Number(b.dataset.index);
        });

        let visibleCount = 0;

        sorted.forEach((row) => {
            tableBody.appendChild(row);
            const matchesDept = activeDept === 'ALL' || row.dataset.dept === activeDept;
            const matchesStatus = selectedStatus === 'ALL' || row.dataset.status === selectedStatus;
            const matchesSearch = !query || row.textContent.toLowerCase().includes(query);
            const show = matchesDept && matchesStatus && matchesSearch;

            row.style.display = show ? '' : 'none';
            if (show) {
                visibleCount += 1;
                const idxCell = row.querySelector('.cell-index');
                if (idxCell) idxCell.textContent = visibleCount;
            }
        });

        if (recordCountBadge) {
            recordCountBadge.textContent = `${visibleCount} Record${visibleCount === 1 ? '' : 's'}`;
        }
        if (noMatchesBox) {
            noMatchesBox.hidden = visibleCount > 0;
        }
    };

    /* 4. Department Directory Live Search */
    const applyDeptsView = () => {
        const query = (searchInput?.value || '').trim().toLowerCase();
        let visibleCount = 0;

        deptCards.forEach((card) => {
            const match = !query || card.textContent.toLowerCase().includes(query);
            card.style.display = match ? '' : 'none';
            if (match) visibleCount += 1;
        });

        if (recordCountBadge) {
            recordCountBadge.textContent = `${visibleCount} Department${visibleCount === 1 ? '' : 's'}`;
        }
        if (deptNoMatchesBox) {
            deptNoMatchesBox.hidden = visibleCount > 0;
        }
    };

    const selectDept = (deptKey) => {
        activeDept = deptKey || 'ALL';
        filterBar?.querySelectorAll('.hr-filter-chip').forEach((btn) => {
            btn.classList.toggle('active', btn.dataset.filter === activeDept);
        });
        if (activeTab !== 'employees') {
            switchTab('employees');
        } else {
            applyEmployeesView();
        }
    };

    filterBar?.addEventListener('click', (e) => {
        const chip = e.target.closest('.hr-filter-chip');
        if (!chip) return;
        selectDept(chip.dataset.filter);
    });

    /* Clickable Mix Bar Segments & Legend Buttons */
    document.querySelectorAll('[data-jump-dept]').forEach((btn) => {
        btn.addEventListener('click', () => {
            const target = btn.dataset.jumpDept;
            selectDept(activeDept === target ? 'ALL' : target);
        });
    });

    /* Jump from Department Card -> Filtered Employees */
    document.querySelectorAll('.hr-dept-jump[data-filter-dept]').forEach((btn) => {
        btn.addEventListener('click', () => {
            const deptName = btn.dataset.filterDept;
            if (statusFilter) statusFilter.value = 'ALL';
            selectDept(deptName);
        });
    });

    statusFilter?.addEventListener('change', applyEmployeesView);
    sortSelect?.addEventListener('change', applyEmployeesView);
    searchInput?.addEventListener('input', () => {
        if (activeTab === 'employees') applyEmployeesView();
        else applyDeptsView();
    });

    resetBtn?.addEventListener('click', () => {
        if (statusFilter) statusFilter.value = 'ALL';
        if (sortSelect) sortSelect.value = 'default';
        if (searchInput) searchInput.value = '';
        selectDept('ALL');
    });

    /* 5. Employee & Payslip Quick-Inspect Modal */
    const modalBackdrop = document.getElementById('hrDetailModal');
    const modalCloseBtn = document.getElementById('hrModalClose');

    const openDetailModal = (row) => {
        if (!modalBackdrop) return;
        const d = row.dataset;

        document.getElementById('hrModalCode').textContent = d.code || '';
        document.getElementById('hrModalTitle').textContent = d.name || '';
        document.getElementById('hrModalSalary').textContent = d.salaryDisplay || '—';
        document.getElementById('hrModalAnnual').textContent = d.annualDisplay ? `Est. Annual CTC: ${d.annualDisplay}` : 'Compensation on file';
        document.getElementById('hrModalRole').textContent = d.role || 'Plant Staff';
        document.getElementById('hrModalShift').textContent = d.shift || 'General Shift';
        document.getElementById('hrModalJoined').textContent = d.joined || '—';
        document.getElementById('hrModalShare').textContent = `${d.payrollShare || 0}%`;
        document.getElementById('hrModalEmpId').textContent = d.code || '—';

        const statusBadge = document.getElementById('hrModalStatus');
        statusBadge.className = `erp-status-pill tone-${d.statusTone || 'green'}`;
        statusBadge.textContent = d.statusLabel || d.status;

        const deptPill = document.getElementById('hrModalDeptPill');
        deptPill.className = `hr-dept-tag tone-${d.deptTone || 'cyan'}`;
        deptPill.textContent = d.dept || 'Operations';

        const attPct = Math.max(0, Math.min(100, Number(d.attendance) || 0));
        document.getElementById('hrModalAttPct').textContent = `${attPct}%`;
        const attBar = document.getElementById('hrModalAttBar');
        attBar.className = `progress-fill tone-${d.attendanceTone || 'green'}`;
        attBar.style.width = `${attPct}%`;

        const contactParts = [d.phone, d.email].filter(Boolean);
        const contactBox = document.getElementById('hrModalContactBox');
        const contactText = document.getElementById('hrModalContact');
        if (contactParts.length && contactBox && contactText) {
            contactText.textContent = contactParts.join(' · ');
            contactBox.hidden = false;
        } else if (contactBox) {
            contactBox.hidden = true;
        }

        const notesBox = document.getElementById('hrModalNotesBox');
        const notesText = document.getElementById('hrModalNotes');
        if (d.notes && notesBox && notesText) {
            notesText.textContent = d.notes;
            notesBox.hidden = false;
        } else if (notesBox) {
            notesBox.hidden = true;
        }

        modalBackdrop.classList.add('open');
        modalBackdrop.setAttribute('aria-hidden', 'false');
    };

    const closeDetailModal = () => {
        if (!modalBackdrop) return;
        modalBackdrop.classList.remove('open');
        modalBackdrop.setAttribute('aria-hidden', 'true');
    };

    tableBody?.addEventListener('click', (e) => {
        const row = e.target.closest('tr.emp-row');
        if (row) openDetailModal(row);
    });

    tableBody?.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
            const row = e.target.closest('tr.emp-row');
            if (row) {
                e.preventDefault();
                openDetailModal(row);
            }
        }
    });

    modalCloseBtn?.addEventListener('click', closeDetailModal);
    modalBackdrop?.addEventListener('click', (e) => {
        if (e.target === modalBackdrop) closeDetailModal();
    });
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && modalBackdrop?.classList.contains('open')) {
            closeDetailModal();
        }
    });
});