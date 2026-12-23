document.addEventListener('DOMContentLoaded', () => {
    /* Fallback SVG if wrench icon isn't registered under that key */
    const wrenchSvg = '<svg viewBox="0 0 24 24"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg>';
    document.querySelectorAll('.erp-icon[data-icon="wrench"]').forEach((el) => {
        if (!el.querySelector('svg')) el.innerHTML = wrenchSvg;
    });

    const tableBody = document.querySelector('#erpModuleTable tbody');
    const allRows = tableBody ? Array.from(tableBody.querySelectorAll('tr.mt-row')) : [];
    const zoneCards = Array.from(document.querySelectorAll('#mtZoneGrid .mt-zone-card'));

    const tabButtons = document.querySelectorAll('.mt-tab-btn');
    const machinesSection = document.getElementById('mtMachinesSection');
    const zonesSection = document.getElementById('mtZonesSection');
    const ordersToolbar = document.getElementById('mtOrdersToolbar');

    const filterBar = document.getElementById('erpStatusFilters');
    const zoneFilter = document.getElementById('mtZoneFilter');
    const sortSelect = document.getElementById('mtSortSelect');
    const searchInput = document.getElementById('erpGlobalSearch');
    const recordCountBadge = document.getElementById('erpRecordCount');
    const noMatchesBox = document.getElementById('mtNoMatches');
    const zoneNoMatchesBox = document.getElementById('mtZoneNoMatches');
    const resetBtn = document.getElementById('mtResetFilters');

    let activeTab = 'machines';
    let activeStatus = 'ALL';

    /* 1. Animate Fleet Status Mix Segments */
    requestAnimationFrame(() => {
        document.querySelectorAll('.mt-mix-seg[data-width]').forEach((seg) => {
            const pct = Math.max(0, Math.min(100, Number(seg.dataset.width) || 0));
            seg.style.width = `${pct}%`;
        });
    });

    /* 2. Tab Switching (Machine Fleet <-> Shop Zones) */
    const switchTab = (tabName) => {
        activeTab = tabName === 'zones' ? 'zones' : 'machines';
        const isMachines = activeTab === 'machines';

        tabButtons.forEach((btn) => {
            const isActive = btn.dataset.tab === activeTab;
            btn.classList.toggle('active', isActive);
            btn.setAttribute('aria-selected', String(isActive));
        });

        if (machinesSection) machinesSection.hidden = !isMachines;
        if (ordersToolbar) ordersToolbar.hidden = !isMachines;
        if (zonesSection) zonesSection.hidden = isMachines;

        if (isMachines) {
            applyMachinesView();
        } else {
            applyZonesView();
            requestAnimationFrame(() => {
                zonesSection?.querySelectorAll('.progress-fill[data-progress]').forEach((bar) => {
                    bar.style.width = `${Math.max(0, Math.min(100, Number(bar.dataset.progress) || 0))}%`;
                });
            });
        }
    };

    tabButtons.forEach((btn) => {
        btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });

    /* 3. Machines Filter + Sort Engine */
    const applyMachinesView = () => {
        if (!tableBody) return;
        const query = (searchInput?.value || '').trim().toLowerCase();
        const selectedZone = zoneFilter?.value || 'ALL';
        const sortBy = sortSelect?.value || 'default';

        const sorted = [...allRows].sort((a, b) => {
            if (sortBy === 'priority_asc') return Number(a.dataset.priority) - Number(b.dataset.priority);
            if (sortBy === 'health_asc') return Number(a.dataset.health) - Number(b.dataset.health);
            if (sortBy === 'health_desc') return Number(b.dataset.health) - Number(a.dataset.health);
            if (sortBy === 'next_asc') {
                const da = a.dataset.nextIso || '9999-12-31';
                const db = b.dataset.nextIso || '9999-12-31';
                return da.localeCompare(db);
            }
            if (sortBy === 'name_asc') return (a.dataset.name || '').localeCompare(b.dataset.name || '');
            return Number(a.dataset.index) - Number(b.dataset.index);
        });

        let visibleCount = 0;

        sorted.forEach((row) => {
            tableBody.appendChild(row);
            const matchesStatus = activeStatus === 'ALL' || row.dataset.status === activeStatus;
            const matchesZone = selectedZone === 'ALL' || row.dataset.zone === selectedZone;
            const matchesSearch = !query || row.textContent.toLowerCase().includes(query);
            const show = matchesStatus && matchesZone && matchesSearch;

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

    /* 4. Shop Zones Live Search */
    const applyZonesView = () => {
        const query = (searchInput?.value || '').trim().toLowerCase();
        let visibleCount = 0;

        zoneCards.forEach((card) => {
            const match = !query || card.textContent.toLowerCase().includes(query);
            card.style.display = match ? '' : 'none';
            if (match) visibleCount += 1;
        });

        if (recordCountBadge) {
            recordCountBadge.textContent = `${visibleCount} Zone${visibleCount === 1 ? '' : 's'}`;
        }
        if (zoneNoMatchesBox) {
            zoneNoMatchesBox.hidden = visibleCount > 0;
        }
    };

    const selectStatus = (statusKey) => {
        activeStatus = statusKey || 'ALL';
        filterBar?.querySelectorAll('.mt-filter-chip').forEach((btn) => {
            btn.classList.toggle('active', btn.dataset.filter === activeStatus);
        });
        if (activeTab !== 'machines') {
            switchTab('machines');
        } else {
            applyMachinesView();
        }
    };

    filterBar?.addEventListener('click', (e) => {
        const chip = e.target.closest('.mt-filter-chip');
        if (!chip) return;
        selectStatus(chip.dataset.filter);
    });

    /* Clickable Mix Bar Segments & Legend Buttons */
    document.querySelectorAll('[data-jump-status]').forEach((btn) => {
        btn.addEventListener('click', () => {
            const target = btn.dataset.jumpStatus;
            selectStatus(activeStatus === target ? 'ALL' : target);
        });
    });

    /* Jump from Shop Zone Card -> Filtered Machines */
    document.querySelectorAll('.mt-zone-jump[data-filter-zone]').forEach((btn) => {
        btn.addEventListener('click', () => {
            const zName = btn.dataset.filterZone;
            if (zoneFilter) {
                const exists = Array.from(zoneFilter.options).some((opt) => opt.value === zName);
                zoneFilter.value = exists ? zName : 'ALL';
            }
            if (searchInput && (!zoneFilter || zoneFilter.value === 'ALL')) {
                searchInput.value = zName;
            }
            activeStatus = 'ALL';
            filterBar?.querySelectorAll('.mt-filter-chip').forEach((chip) => {
                chip.classList.toggle('active', chip.dataset.filter === 'ALL');
            });
            switchTab('machines');
        });
    });

    zoneFilter?.addEventListener('change', applyMachinesView);
    sortSelect?.addEventListener('change', applyMachinesView);
    searchInput?.addEventListener('input', () => {
        if (activeTab === 'machines') applyMachinesView();
        else applyZonesView();
    });

    resetBtn?.addEventListener('click', () => {
        if (zoneFilter) zoneFilter.value = 'ALL';
        if (sortSelect) sortSelect.value = 'default';
        if (searchInput) searchInput.value = '';
        selectStatus('ALL');
    });

    /* 5. Machine Quick-Inspect Modal */
    const modalBackdrop = document.getElementById('mtDetailModal');
    const modalCloseBtn = document.getElementById('mtModalClose');

    const openDetailModal = (row) => {
        if (!modalBackdrop) return;
        const d = row.dataset;

        document.getElementById('mtModalCode').textContent = d.code || '';
        document.getElementById('mtModalTitle').textContent = d.name || '';
        document.getElementById('mtModalZone').textContent = d.zone || 'Production Floor';
        document.getElementById('mtModalTech').textContent = d.technician || 'Maintenance Team';
        document.getElementById('mtModalLast').textContent = d.lastDisplay || '—';
        document.getElementById('mtModalNext').textContent = d.nextDisplay || 'Scheduled';
        document.getElementById('mtModalHours').textContent = d.hours || 'Tracked Live';
        document.getElementById('mtModalUpdated').textContent = d.updated || '—';

        const statusBadge = document.getElementById('mtModalStatus');
        statusBadge.className = `erp-status-pill tone-${d.statusTone || 'cyan'}`;
        statusBadge.textContent = d.statusLabel || d.status;

        const dueTag = document.getElementById('mtModalDueTag');
        if (dueTag) {
            if (d.status === 'DOWN') {
                dueTag.textContent = 'Breakdown Alert';
                dueTag.className = 'mt-alert-tag tag-red';
                dueTag.hidden = false;
            } else if (d.dueState === 'overdue') {
                dueTag.textContent = 'Service Overdue';
                dueTag.className = 'mt-alert-tag tag-red';
                dueTag.hidden = false;
            } else if (d.dueState === 'soon') {
                dueTag.textContent = 'Service Due Soon';
                dueTag.className = 'mt-alert-tag tag-amber';
                dueTag.hidden = false;
            } else {
                dueTag.hidden = true;
            }
        }

        document.querySelectorAll('#mtModalStates .mt-state-pill').forEach((pill) => {
            pill.className = 'mt-state-pill';
            if (pill.dataset.state === d.status) {
                pill.classList.add(`active-${d.statusTone || 'cyan'}`);
            }
        });

        const healthPct = Math.max(0, Math.min(100, Number(d.health) || 0));
        document.getElementById('mtModalHealthPct').textContent = d.healthDisplay || `${healthPct}%`;
        const healthBar = document.getElementById('mtModalHealthBar');
        healthBar.className = `progress-fill tone-${d.statusTone || 'green'}`;
        healthBar.style.width = `${healthPct}%`;

        const notesBox = document.getElementById('mtModalNotesBox');
        const notesText = document.getElementById('mtModalNotes');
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
        const row = e.target.closest('tr.mt-row');
        if (row) openDetailModal(row);
    });

    tableBody?.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
            const row = e.target.closest('tr.mt-row');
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