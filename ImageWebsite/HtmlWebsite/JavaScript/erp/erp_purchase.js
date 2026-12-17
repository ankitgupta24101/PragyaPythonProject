document.addEventListener('DOMContentLoaded', () => {
    const tableBody = document.querySelector('#erpModuleTable tbody');
    const allRows = tableBody ? Array.from(tableBody.querySelectorAll('tr.po-row')) : [];
    const vendorCards = Array.from(document.querySelectorAll('#poVendorGrid .po-vendor-card'));

    const tabButtons = document.querySelectorAll('.po-tab-btn');
    const ordersSection = document.getElementById('poOrdersSection');
    const vendorsSection = document.getElementById('poVendorsSection');
    const ordersToolbar = document.getElementById('poOrdersToolbar');

    const filterBar = document.getElementById('erpStatusFilters');
    const vendorFilter = document.getElementById('poVendorFilter');
    const sortSelect = document.getElementById('poSortSelect');
    const searchInput = document.getElementById('erpGlobalSearch');
    const recordCountBadge = document.getElementById('erpRecordCount');
    const noMatchesBox = document.getElementById('poNoMatches');
    const vendorNoMatchesBox = document.getElementById('poVendorNoMatches');
    const resetBtn = document.getElementById('poResetFilters');

    let activeTab = 'orders';
    let activeStatus = 'ALL';

    /* 1. Animate Order Fulfillment Mix Segments */
    requestAnimationFrame(() => {
        document.querySelectorAll('.po-mix-seg[data-width]').forEach((seg) => {
            const pct = Math.max(0, Math.min(100, Number(seg.dataset.width) || 0));
            seg.style.width = `${pct}%`;
        });
    });

    /* 2. Tab Switching (Purchase Orders <-> Vendor Directory) */
    const switchTab = (tabName) => {
        activeTab = tabName === 'vendors' ? 'vendors' : 'orders';
        const isOrders = activeTab === 'orders';

        tabButtons.forEach((btn) => {
            const isActive = btn.dataset.tab === activeTab;
            btn.classList.toggle('active', isActive);
            btn.setAttribute('aria-selected', String(isActive));
        });

        if (ordersSection) ordersSection.hidden = !isOrders;
        if (ordersToolbar) ordersToolbar.hidden = !isOrders;
        if (vendorsSection) vendorsSection.hidden = isOrders;

        if (isOrders) {
            applyOrdersView();
        } else {
            applyVendorsView();
        }
    };

    tabButtons.forEach((btn) => {
        btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });

    /* 3. Purchase Orders Filter + Sort Engine */
    const applyOrdersView = () => {
        if (!tableBody) return;
        const query = (searchInput?.value || '').trim().toLowerCase();
        const selectedVendor = vendorFilter?.value || 'ALL';
        const sortBy = sortSelect?.value || 'default';

        const sorted = [...allRows].sort((a, b) => {
            if (sortBy === 'amount_desc') return Number(b.dataset.amount) - Number(a.dataset.amount);
            if (sortBy === 'amount_asc') return Number(a.dataset.amount) - Number(b.dataset.amount);
            if (sortBy === 'date_desc') return (b.dataset.orderDate || '').localeCompare(a.dataset.orderDate || '');
            if (sortBy === 'date_asc') return (a.dataset.orderDate || '').localeCompare(b.dataset.orderDate || '');
            if (sortBy === 'vendor_asc') return (a.dataset.vendor || '').localeCompare(b.dataset.vendor || '');
            return Number(a.dataset.index) - Number(b.dataset.index);
        });

        let visibleCount = 0;

        sorted.forEach((row) => {
            tableBody.appendChild(row);
            const matchesStatus = activeStatus === 'ALL' || row.dataset.status === activeStatus;
            const matchesVendor = selectedVendor === 'ALL' || row.dataset.vendor === selectedVendor;
            const matchesSearch = !query || row.textContent.toLowerCase().includes(query);
            const show = matchesStatus && matchesVendor && matchesSearch;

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

    /* 4. Vendor Directory Live Search */
    const applyVendorsView = () => {
        const query = (searchInput?.value || '').trim().toLowerCase();
        let visibleCount = 0;

        vendorCards.forEach((card) => {
            const match = !query || card.textContent.toLowerCase().includes(query);
            card.style.display = match ? '' : 'none';
            if (match) visibleCount += 1;
        });

        if (recordCountBadge) {
            recordCountBadge.textContent = `${visibleCount} Vendor${visibleCount === 1 ? '' : 's'}`;
        }
        if (vendorNoMatchesBox) {
            vendorNoMatchesBox.hidden = visibleCount > 0;
        }
    };

    const selectStatus = (statusKey) => {
        activeStatus = statusKey || 'ALL';
        filterBar?.querySelectorAll('.po-filter-chip').forEach((btn) => {
            btn.classList.toggle('active', btn.dataset.filter === activeStatus);
        });
        if (activeTab !== 'orders') {
            switchTab('orders');
        } else {
            applyOrdersView();
        }
    };

    filterBar?.addEventListener('click', (e) => {
        const chip = e.target.closest('.po-filter-chip');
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

    /* Jump from Vendor Card -> Filtered Purchase Orders */
    document.querySelectorAll('.po-vendor-jump[data-filter-vendor]').forEach((btn) => {
        btn.addEventListener('click', () => {
            const vendorName = btn.dataset.filterVendor;
            if (vendorFilter) {
                const exists = Array.from(vendorFilter.options).some((opt) => opt.value === vendorName);
                vendorFilter.value = exists ? vendorName : 'ALL';
            }
            if (searchInput && (!vendorFilter || vendorFilter.value === 'ALL')) {
                searchInput.value = vendorName;
            }
            activeStatus = 'ALL';
            filterBar?.querySelectorAll('.po-filter-chip').forEach((chip) => {
                chip.classList.toggle('active', chip.dataset.filter === 'ALL');
            });
            switchTab('orders');
        });
    });

    vendorFilter?.addEventListener('change', applyOrdersView);
    sortSelect?.addEventListener('change', applyOrdersView);
    searchInput?.addEventListener('input', () => {
        if (activeTab === 'orders') applyOrdersView();
        else applyVendorsView();
    });

    resetBtn?.addEventListener('click', () => {
        if (vendorFilter) vendorFilter.value = 'ALL';
        if (sortSelect) sortSelect.value = 'default';
        if (searchInput) searchInput.value = '';
        selectStatus('ALL');
    });

    /* 5. PO Quick-Inspect Modal */
    const modalBackdrop = document.getElementById('poDetailModal');
    const modalCloseBtn = document.getElementById('poModalClose');

    const openDetailModal = (row) => {
        if (!modalBackdrop) return;
        const d = row.dataset;

        document.getElementById('poModalCode').textContent = d.po || '';
        document.getElementById('poModalTitle').textContent = d.vendor || '';
        document.getElementById('poModalItem').textContent = d.item || '—';
        document.getElementById('poModalQty').textContent = d.qty || '—';
        document.getElementById('poModalOrderDate').textContent = d.orderDateDisplay || '—';
        document.getElementById('poModalDelivery').textContent = d.deliveryDisplay || '—';
        document.getElementById('poModalAmount').textContent = d.amountDisplay || '—';
        document.getElementById('poModalContact').textContent = d.vendorContact || 'Not listed';
        document.getElementById('poModalPhone').textContent = d.vendorPhone || 'Not listed';

        const statusBadge = document.getElementById('poModalStatus');
        statusBadge.className = `erp-status-pill tone-${d.statusTone || 'cyan'}`;
        statusBadge.textContent = d.statusLabel || d.status;

        const overdueBadge = document.getElementById('poModalOverdue');
        if (overdueBadge) overdueBadge.hidden = d.overdue !== '1';

        const stepNum = Number(d.stageStep) || 1;
        document.querySelectorAll('#poModalStepper .po-step').forEach((stepEl) => {
            const s = Number(stepEl.dataset.step);
            stepEl.classList.toggle('done', s < stepNum || (stepNum === 3 && s === 3));
            stepEl.classList.toggle('active', s === stepNum && stepNum < 3);
        });

        const notesBox = document.getElementById('poModalNotesBox');
        const notesText = document.getElementById('poModalNotes');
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
        const row = e.target.closest('tr.po-row');
        if (row) openDetailModal(row);
    });

    tableBody?.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
            const row = e.target.closest('tr.po-row');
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