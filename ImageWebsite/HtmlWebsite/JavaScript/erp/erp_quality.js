document.addEventListener('DOMContentLoaded', () => {
    const tableBody = document.querySelector('#erpModuleTable tbody');
    const allRows = tableBody ? Array.from(tableBody.querySelectorAll('tr.qc-row')) : [];
    const inspectorCards = Array.from(document.querySelectorAll('#qcInspectorGrid .qc-inspector-card'));

    const tabButtons = document.querySelectorAll('.qc-tab-btn');
    const inspectionsSection = document.getElementById('qcInspectionsSection');
    const inspectorsSection = document.getElementById('qcInspectorsSection');
    const ordersToolbar = document.getElementById('qcOrdersToolbar');

    const filterBar = document.getElementById('erpStatusFilters');
    const inspectorFilter = document.getElementById('qcInspectorFilter');
    const sortSelect = document.getElementById('qcSortSelect');
    const searchInput = document.getElementById('erpGlobalSearch');
    const recordCountBadge = document.getElementById('erpRecordCount');
    const noMatchesBox = document.getElementById('qcNoMatches');
    const inspectorNoMatchesBox = document.getElementById('qcInspectorNoMatches');
    const resetBtn = document.getElementById('qcResetFilters');

    let activeTab = 'inspections';
    let activeStatus = 'ALL';

    /* 1. Animate Outcome Mix Segments */
    requestAnimationFrame(() => {
        document.querySelectorAll('.qc-mix-seg[data-width]').forEach((seg) => {
            const pct = Math.max(0, Math.min(100, Number(seg.dataset.width) || 0));
            seg.style.width = `${pct}%`;
        });
    });

    /* 2. Tab Switching (Inspections <-> Inspectors) */
    const switchTab = (tabName) => {
        activeTab = tabName === 'inspectors' ? 'inspectors' : 'inspections';
        const isInspections = activeTab === 'inspections';

        tabButtons.forEach((btn) => {
            const isActive = btn.dataset.tab === activeTab;
            btn.classList.toggle('active', isActive);
            btn.setAttribute('aria-selected', String(isActive));
        });

        if (inspectionsSection) inspectionsSection.hidden = !isInspections;
        if (ordersToolbar) ordersToolbar.hidden = !isInspections;
        if (inspectorsSection) inspectorsSection.hidden = isInspections;

        if (isInspections) {
            applyInspectionsView();
        } else {
            applyInspectorsView();
            requestAnimationFrame(() => {
                inspectorsSection?.querySelectorAll('.progress-fill[data-progress]').forEach((bar) => {
                    bar.style.width = `${Math.max(0, Math.min(100, Number(bar.dataset.progress) || 0))}%`;
                });
            });
        }
    };

    tabButtons.forEach((btn) => {
        btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });

    /* 3. Inspections Filter + Sort Engine */
    const applyInspectionsView = () => {
        if (!tableBody) return;
        const query = (searchInput?.value || '').trim().toLowerCase();
        const selectedInspector = inspectorFilter?.value || 'ALL';
        const sortBy = sortSelect?.value || 'default';

        const sorted = [...allRows].sort((a, b) => {
            if (sortBy === 'date_desc') return (b.dataset.dateIso || '').localeCompare(a.dataset.dateIso || '');
            if (sortBy === 'date_asc') return (a.dataset.dateIso || '').localeCompare(b.dataset.dateIso || '');
            if (sortBy === 'defects_desc') return Number(b.dataset.defects) - Number(a.dataset.defects);
            if (sortBy === 'yield_asc') return Number(a.dataset.yield) - Number(b.dataset.yield);
            if (sortBy === 'batch_asc') return (a.dataset.code || '').localeCompare(b.dataset.code || '');
            return Number(a.dataset.index) - Number(b.dataset.index);
        });

        let visibleCount = 0;

        sorted.forEach((row) => {
            tableBody.appendChild(row);
            const matchesStatus = activeStatus === 'ALL' || row.dataset.status === activeStatus;
            const matchesInspector = selectedInspector === 'ALL' || row.dataset.inspector === selectedInspector;
            const matchesSearch = !query || row.textContent.toLowerCase().includes(query);
            const show = matchesStatus && matchesInspector && matchesSearch;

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

    /* 4. Inspector Directory Live Search */
    const applyInspectorsView = () => {
        const query = (searchInput?.value || '').trim().toLowerCase();
        let visibleCount = 0;

        inspectorCards.forEach((card) => {
            const match = !query || card.textContent.toLowerCase().includes(query);
            card.style.display = match ? '' : 'none';
            if (match) visibleCount += 1;
        });

        if (recordCountBadge) {
            recordCountBadge.textContent = `${visibleCount} Inspector${visibleCount === 1 ? '' : 's'}`;
        }
        if (inspectorNoMatchesBox) {
            inspectorNoMatchesBox.hidden = visibleCount > 0;
        }
    };

    const selectStatus = (statusKey) => {
        activeStatus = statusKey || 'ALL';
        filterBar?.querySelectorAll('.qc-filter-chip').forEach((btn) => {
            btn.classList.toggle('active', btn.dataset.filter === activeStatus);
        });
        if (activeTab !== 'inspections') {
            switchTab('inspections');
        } else {
            applyInspectionsView();
        }
    };

    filterBar?.addEventListener('click', (e) => {
        const chip = e.target.closest('.qc-filter-chip');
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

    /* Jump from Inspector Card -> Filtered QC Inspections */
    document.querySelectorAll('.qc-insp-jump[data-filter-inspector]').forEach((btn) => {
        btn.addEventListener('click', () => {
            const inspName = btn.dataset.filterInspector;
            if (inspectorFilter) {
                const exists = Array.from(inspectorFilter.options).some((opt) => opt.value === inspName);
                inspectorFilter.value = exists ? inspName : 'ALL';
            }
            if (searchInput && (!inspectorFilter || inspectorFilter.value === 'ALL')) {
                searchInput.value = inspName;
            }
            activeStatus = 'ALL';
            filterBar?.querySelectorAll('.qc-filter-chip').forEach((chip) => {
                chip.classList.toggle('active', chip.dataset.filter === 'ALL');
            });
            switchTab('inspections');
        });
    });

    inspectorFilter?.addEventListener('change', applyInspectionsView);
    sortSelect?.addEventListener('change', applyInspectionsView);
    searchInput?.addEventListener('input', () => {
        if (activeTab === 'inspections') applyInspectionsView();
        else applyInspectorsView();
    });

    resetBtn?.addEventListener('click', () => {
        if (inspectorFilter) inspectorFilter.value = 'ALL';
        if (sortSelect) sortSelect.value = 'default';
        if (searchInput) searchInput.value = '';
        selectStatus('ALL');
    });

    /* 5. QC Quick-Inspect Audit Modal */
    const modalBackdrop = document.getElementById('qcDetailModal');
    const modalCloseBtn = document.getElementById('qcModalClose');

    const openDetailModal = (row) => {
        if (!modalBackdrop) return;
        const d = row.dataset;
        const isFailed = d.failed === '1';

        document.getElementById('qcModalCode').textContent = d.code || '';
        document.getElementById('qcModalTitle').textContent = d.product || '';
        document.getElementById('qcModalOrder').textContent = d.order || '—';
        document.getElementById('qcModalInspector').textContent = d.inspector || 'QA Lab Team';
        document.getElementById('qcModalSample').textContent = d.sample || 'Standard Lot';
        document.getElementById('qcModalDefects').textContent = d.defectsDisplay || '0';
        document.getElementById('qcModalStage').textContent = d.stage || 'Final QA';
        document.getElementById('qcModalDate').textContent = d.dateDisplay || '—';

        const statusBadge = document.getElementById('qcModalStatus');
        statusBadge.className = `erp-status-pill tone-${d.statusTone || 'cyan'}`;
        statusBadge.textContent = d.statusLabel || d.status;

        const failedTag = document.getElementById('qcModalFailedTag');
        if (failedTag) failedTag.hidden = !isFailed;

        const finalLabel = document.getElementById('qcStepFinalLabel');
        if (finalLabel) finalLabel.textContent = isFailed ? 'Failed' : (d.status === 'REWORK' ? 'Rework' : 'Passed');

        const stepNum = Number(d.stageStep) || 1;
        document.querySelectorAll('#qcModalStepper .qc-step').forEach((stepEl) => {
            const s = Number(stepEl.dataset.step);
            stepEl.classList.remove('done', 'active', 'failed');
            if (isFailed) {
                if (s < 3) stepEl.classList.add('done');
                else stepEl.classList.add('failed');
            } else if (stepNum >= 3) {
                stepEl.classList.add('done');
            } else {
                if (s < stepNum) stepEl.classList.add('done');
                else if (s === stepNum) stepEl.classList.add('active');
            }
        });

        const yieldPct = Math.max(0, Math.min(100, Number(d.yield) || 0));
        document.getElementById('qcModalYieldPct').textContent = d.yieldDisplay || `${yieldPct}%`;
        const yieldBar = document.getElementById('qcModalYieldBar');
        yieldBar.className = `progress-fill tone-${d.statusTone || 'green'}`;
        yieldBar.style.width = `${yieldPct}%`;

        const notesBox = document.getElementById('qcModalNotesBox');
        const notesText = document.getElementById('qcModalNotes');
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
        const row = e.target.closest('tr.qc-row');
        if (row) openDetailModal(row);
    });

    tableBody?.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
            const row = e.target.closest('tr.qc-row');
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