document.addEventListener('DOMContentLoaded', () => {
    const tableBody = document.querySelector('#erpModuleTable tbody');
    const allRows = tableBody ? Array.from(tableBody.querySelectorAll('tr.so-row')) : [];
    const customerCards = Array.from(document.querySelectorAll('#soCustomerGrid .so-customer-card'));

    const tabButtons = document.querySelectorAll('.so-tab-btn');
    const ordersSection = document.getElementById('soOrdersSection');
    const customersSection = document.getElementById('soCustomersSection');
    const ordersToolbar = document.getElementById('soOrdersToolbar');

    const filterBar = document.getElementById('erpStatusFilters');
    const customerFilter = document.getElementById('soCustomerFilter');
    const sortSelect = document.getElementById('soSortSelect');
    const searchInput = document.getElementById('erpGlobalSearch');
    const recordCountBadge = document.getElementById('erpRecordCount');
    const noMatchesBox = document.getElementById('soNoMatches');
    const customerNoMatchesBox = document.getElementById('soCustomerNoMatches');
    const resetBtn = document.getElementById('soResetFilters');

    let activeTab = 'orders';
    let activeStatus = 'ALL';

    /* 1. Animate Dispatch Pipeline Mix Segments */
    requestAnimationFrame(() => {
        document.querySelectorAll('.so-mix-seg[data-width]').forEach((seg) => {
            const pct = Math.max(0, Math.min(100, Number(seg.dataset.width) || 0));
            seg.style.width = `${pct}%`;
        });
    });

    /* 2. Tab Switching (Sales Orders <-> Customers) */
    const switchTab = (tabName) => {
        activeTab = tabName === 'customers' ? 'customers' : 'orders';
        const isOrders = activeTab === 'orders';

        tabButtons.forEach((btn) => {
            const isActive = btn.dataset.tab === activeTab;
            btn.classList.toggle('active', isActive);
            btn.setAttribute('aria-selected', String(isActive));
        });

        if (ordersSection) ordersSection.hidden = !isOrders;
        if (ordersToolbar) ordersToolbar.hidden = !isOrders;
        if (customersSection) customersSection.hidden = isOrders;

        if (isOrders) {
            applyOrdersView();
        } else {
            applyCustomersView();
            /* Trigger fulfillment bar fills when Customers tab becomes visible */
            requestAnimationFrame(() => {
                customersSection?.querySelectorAll('.progress-fill[data-progress]').forEach((bar) => {
                    bar.style.width = `${Math.max(0, Math.min(100, Number(bar.dataset.progress) || 0))}%`;
                });
            });
        }
    };

    tabButtons.forEach((btn) => {
        btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });

    /* 3. Sales Orders Filter + Sort Engine */
    const applyOrdersView = () => {
        if (!tableBody) return;
        const query = (searchInput?.value || '').trim().toLowerCase();
        const selectedCustomer = customerFilter?.value || 'ALL';
        const sortBy = sortSelect?.value || 'default';

        const sorted = [...allRows].sort((a, b) => {
            if (sortBy === 'amount_desc') return Number(b.dataset.amount) - Number(a.dataset.amount);
            if (sortBy === 'amount_asc') return Number(a.dataset.amount) - Number(b.dataset.amount);
            if (sortBy === 'date_desc') return (b.dataset.orderDate || '').localeCompare(a.dataset.orderDate || '');
            if (sortBy === 'date_asc') return (a.dataset.orderDate || '').localeCompare(b.dataset.orderDate || '');
            if (sortBy === 'customer_asc') return (a.dataset.customer || '').localeCompare(b.dataset.customer || '');
            return Number(a.dataset.index) - Number(b.dataset.index);
        });

        let visibleCount = 0;

        sorted.forEach((row) => {
            tableBody.appendChild(row);
            const matchesStatus = activeStatus === 'ALL' || row.dataset.status === activeStatus;
            const matchesCustomer = selectedCustomer === 'ALL' || row.dataset.customer === selectedCustomer;
            const matchesSearch = !query || row.textContent.toLowerCase().includes(query);
            const show = matchesStatus && matchesCustomer && matchesSearch;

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

    /* 4. Customer Directory Live Search */
    const applyCustomersView = () => {
        const query = (searchInput?.value || '').trim().toLowerCase();
        let visibleCount = 0;

        customerCards.forEach((card) => {
            const match = !query || card.textContent.toLowerCase().includes(query);
            card.style.display = match ? '' : 'none';
            if (match) visibleCount += 1;
        });

        if (recordCountBadge) {
            recordCountBadge.textContent = `${visibleCount} Customer${visibleCount === 1 ? '' : 's'}`;
        }
        if (customerNoMatchesBox) {
            customerNoMatchesBox.hidden = visibleCount > 0;
        }
    };

    const selectStatus = (statusKey) => {
        activeStatus = statusKey || 'ALL';
        filterBar?.querySelectorAll('.so-filter-chip').forEach((btn) => {
            btn.classList.toggle('active', btn.dataset.filter === activeStatus);
        });
        if (activeTab !== 'orders') {
            switchTab('orders');
        } else {
            applyOrdersView();
        }
    };

    filterBar?.addEventListener('click', (e) => {
        const chip = e.target.closest('.so-filter-chip');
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

    /* Jump from Customer Card -> Filtered Sales Orders */
    document.querySelectorAll('.so-cust-jump[data-filter-customer]').forEach((btn) => {
        btn.addEventListener('click', () => {
            const custName = btn.dataset.filterCustomer;
            if (customerFilter) {
                const exists = Array.from(customerFilter.options).some((opt) => opt.value === custName);
                customerFilter.value = exists ? custName : 'ALL';
            }
            if (searchInput && (!customerFilter || customerFilter.value === 'ALL')) {
                searchInput.value = custName;
            }
            activeStatus = 'ALL';
            filterBar?.querySelectorAll('.so-filter-chip').forEach((chip) => {
                chip.classList.toggle('active', chip.dataset.filter === 'ALL');
            });
            switchTab('orders');
        });
    });

    customerFilter?.addEventListener('change', applyOrdersView);
    sortSelect?.addEventListener('change', applyOrdersView);
    searchInput?.addEventListener('input', () => {
        if (activeTab === 'orders') applyOrdersView();
        else applyCustomersView();
    });

    resetBtn?.addEventListener('click', () => {
        if (customerFilter) customerFilter.value = 'ALL';
        if (sortSelect) sortSelect.value = 'default';
        if (searchInput) searchInput.value = '';
        selectStatus('ALL');
    });

    /* 5. Sales & Dispatch Quick-Inspect Modal */
    const modalBackdrop = document.getElementById('soDetailModal');
    const modalCloseBtn = document.getElementById('soModalClose');

    const openDetailModal = (row) => {
        if (!modalBackdrop) return;
        const d = row.dataset;

        document.getElementById('soModalCode').textContent = d.so || '';
        document.getElementById('soModalTitle').textContent = d.customer || '';
        document.getElementById('soModalProduct').textContent = d.product || '—';
        document.getElementById('soModalQty').textContent = d.qty || '—';
        document.getElementById('soModalOrderDate').textContent = d.orderDateDisplay || '—';
        document.getElementById('soModalDispatch').textContent = d.dispatchDisplay || '—';
        document.getElementById('soModalAmount').textContent = d.amountDisplay || '—';
        document.getElementById('soModalShare').textContent = `${d.share || 0}%`;
        document.getElementById('soModalDestination').textContent = d.destination || 'Standard Dispatch';
        document.getElementById('soModalTracking').textContent = d.tracking || d.so || '—';

        const statusBadge = document.getElementById('soModalStatus');
        statusBadge.className = `erp-status-pill tone-${d.statusTone || 'cyan'}`;
        statusBadge.textContent = d.statusLabel || d.status;

        const overdueBadge = document.getElementById('soModalOverdue');
        if (overdueBadge) overdueBadge.hidden = d.overdue !== '1';

        const stepNum = Number(d.stageStep) || 0;
        document.querySelectorAll('#soModalStepper .so-step').forEach((stepEl) => {
            const s = Number(stepEl.dataset.step);
            stepEl.classList.toggle('done', stepNum > 0 && (s < stepNum || (stepNum === 4 && s === 4)));
            stepEl.classList.toggle('active', stepNum > 0 && s === stepNum && stepNum < 4);
        });

        const notesBox = document.getElementById('soModalNotesBox');
        const notesText = document.getElementById('soModalNotes');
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
        const row = e.target.closest('tr.so-row');
        if (row) openDetailModal(row);
    });

    tableBody?.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
            const row = e.target.closest('tr.so-row');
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