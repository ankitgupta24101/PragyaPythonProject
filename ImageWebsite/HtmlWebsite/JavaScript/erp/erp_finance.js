document.addEventListener('DOMContentLoaded', () => {
    /* Fallback SVGs if wallet / pie-chart keys aren't in erp_dashboard.js icon map */
    const fallbackIcons = {
        wallet: '<svg viewBox="0 0 24 24"><path d="M21 12V7H5a2 2 0 0 1 0-4h14v4"/><path d="M3 5v14a2 2 0 0 0 2 2h16v-5"/><path d="M18 12a2 2 0 0 0 0 4h4v-4Z"/></svg>',
        'pie-chart': '<svg viewBox="0 0 24 24"><path d="M21.21 15.89A10 10 0 1 1 8 2.83"/><path d="M22 12A10 10 0 0 0 12 2v10z"/></svg>',
    };
    Object.entries(fallbackIcons).forEach(([key, svg]) => {
        document.querySelectorAll(`.erp-icon[data-icon="${key}"]`).forEach((el) => {
            if (!el.querySelector('svg')) el.innerHTML = svg;
        });
    });

    const tableBody = document.querySelector('#erpModuleTable tbody');
    const allRows = tableBody ? Array.from(tableBody.querySelectorAll('tr.fn-row')) : [];
    const categoryCards = Array.from(document.querySelectorAll('#fnCategoryGrid .fn-cat-card'));

    const tabButtons = document.querySelectorAll('.fn-tab-btn');
    const ledgerSection = document.getElementById('fnLedgerSection');
    const categoriesSection = document.getElementById('fnCategoriesSection');
    const ledgerToolbar = document.getElementById('fnLedgerToolbar');

    const filterBar = document.getElementById('erpStatusFilters');
    const categoryFilter = document.getElementById('fnCategoryFilter');
    const sortSelect = document.getElementById('fnSortSelect');
    const searchInput = document.getElementById('erpGlobalSearch');
    const recordCountBadge = document.getElementById('erpRecordCount');
    const noMatchesBox = document.getElementById('fnNoMatches');
    const catNoMatchesBox = document.getElementById('fnCatNoMatches');
    const resetBtn = document.getElementById('fnResetFilters');

    let activeTab = 'ledger';
    let activeType = 'ALL';

    /* 1. Animate Cashflow Mix Bar Segments */
    requestAnimationFrame(() => {
        document.querySelectorAll('.fn-mix-seg[data-width]').forEach((seg) => {
            const pct = Math.max(0, Math.min(100, Number(seg.dataset.width) || 0));
            seg.style.width = `${pct}%`;
        });
    });

    /* 2. Tab Switching (Ledger <-> Categories) */
    const switchTab = (tabName) => {
        activeTab = tabName === 'categories' ? 'categories' : 'ledger';
        const isLedger = activeTab === 'ledger';

        tabButtons.forEach((btn) => {
            const isActive = btn.dataset.tab === activeTab;
            btn.classList.toggle('active', isActive);
            btn.setAttribute('aria-selected', String(isActive));
        });

        if (ledgerSection) ledgerSection.hidden = !isLedger;
        if (ledgerToolbar) ledgerToolbar.hidden = !isLedger;
        if (categoriesSection) categoriesSection.hidden = isLedger;

        if (isLedger) {
            applyLedgerView();
        } else {
            applyCategoriesView();
            requestAnimationFrame(() => {
                categoriesSection?.querySelectorAll('.progress-fill[data-progress]').forEach((bar) => {
                    bar.style.width = `${Math.max(0, Math.min(100, Number(bar.dataset.progress) || 0))}%`;
                });
            });
        }
    };

    tabButtons.forEach((btn) => {
        btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });

    /* 3. Ledger Filter + Sort Engine */
    const applyLedgerView = () => {
        if (!tableBody) return;
        const query = (searchInput?.value || '').trim().toLowerCase();
        const selectedCategory = categoryFilter?.value || 'ALL';
        const sortBy = sortSelect?.value || 'default';

        const sorted = [...allRows].sort((a, b) => {
            if (sortBy === 'amount_desc') return Number(b.dataset.amount) - Number(a.dataset.amount);
            if (sortBy === 'amount_asc') return Number(a.dataset.amount) - Number(b.dataset.amount);
            if (sortBy === 'date_desc') return (b.dataset.dateIso || '').localeCompare(a.dataset.dateIso || '');
            if (sortBy === 'date_asc') return (a.dataset.dateIso || '').localeCompare(b.dataset.dateIso || '');
            if (sortBy === 'category_asc') return (a.dataset.category || '').localeCompare(b.dataset.category || '');
            return Number(a.dataset.index) - Number(b.dataset.index);
        });

        let visibleCount = 0;

        sorted.forEach((row) => {
            tableBody.appendChild(row);
            const matchesType = activeType === 'ALL' || row.dataset.type === activeType;
            const matchesCategory = selectedCategory === 'ALL' || row.dataset.category === selectedCategory;
            const matchesSearch = !query || row.textContent.toLowerCase().includes(query);
            const show = matchesType && matchesCategory && matchesSearch;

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

    /* 4. Category Directory Live Search */
    const applyCategoriesView = () => {
        const query = (searchInput?.value || '').trim().toLowerCase();
        let visibleCount = 0;

        categoryCards.forEach((card) => {
            const match = !query || card.textContent.toLowerCase().includes(query);
            card.style.display = match ? '' : 'none';
            if (match) visibleCount += 1;
        });

        if (recordCountBadge) {
            recordCountBadge.textContent = `${visibleCount} Categor${visibleCount === 1 ? 'y' : 'ies'}`;
        }
        if (catNoMatchesBox) {
            catNoMatchesBox.hidden = visibleCount > 0;
        }
    };

    const selectType = (typeKey) => {
        activeType = typeKey || 'ALL';
        filterBar?.querySelectorAll('.fn-filter-chip').forEach((btn) => {
            btn.classList.toggle('active', btn.dataset.filter === activeType);
        });
        if (activeTab !== 'ledger') {
            switchTab('ledger');
        } else {
            applyLedgerView();
        }
    };

    filterBar?.addEventListener('click', (e) => {
        const chip = e.target.closest('.fn-filter-chip');
        if (!chip) return;
        selectType(chip.dataset.filter);
    });

    /* Clickable Mix Bar Segments & Legend Buttons */
    document.querySelectorAll('[data-jump-type]').forEach((btn) => {
        btn.addEventListener('click', () => {
            const target = btn.dataset.jumpType;
            selectType(activeType === target ? 'ALL' : target);
        });
    });

    /* Jump from Category Card -> Filtered Ledger */
    document.querySelectorAll('.fn-cat-jump[data-filter-category]').forEach((btn) => {
        btn.addEventListener('click', () => {
            const catName = btn.dataset.filterCategory;
            if (categoryFilter) {
                const exists = Array.from(categoryFilter.options).some((opt) => opt.value === catName);
                categoryFilter.value = exists ? catName : 'ALL';
            }
            if (searchInput && (!categoryFilter || categoryFilter.value === 'ALL')) {
                searchInput.value = catName;
            }
            activeType = 'ALL';
            filterBar?.querySelectorAll('.fn-filter-chip').forEach((chip) => {
                chip.classList.toggle('active', chip.dataset.filter === 'ALL');
            });
            switchTab('ledger');
        });
    });

    categoryFilter?.addEventListener('change', applyLedgerView);
    sortSelect?.addEventListener('change', applyLedgerView);
    searchInput?.addEventListener('input', () => {
        if (activeTab === 'ledger') applyLedgerView();
        else applyCategoriesView();
    });

    resetBtn?.addEventListener('click', () => {
        if (categoryFilter) categoryFilter.value = 'ALL';
        if (sortSelect) sortSelect.value = 'default';
        if (searchInput) searchInput.value = '';
        selectType('ALL');
    });

    /* 5. Voucher Quick-Inspect Modal */
    const modalBackdrop = document.getElementById('fnDetailModal');
    const modalCloseBtn = document.getElementById('fnModalClose');

    const openDetailModal = (row) => {
        if (!modalBackdrop) return;
        const d = row.dataset;
        const tone = d.typeTone || 'green';

        document.getElementById('fnModalCode').textContent = d.voucher || '';
        document.getElementById('fnModalTitle').textContent = d.title || '';
        document.getElementById('fnModalAmount').textContent = d.amountSigned || '₹ 0';
        document.getElementById('fnModalAmountCompact').textContent = `${d.amountCompact || ''} · ${d.share || 0}% of total ${(d.typeLabel || '').toLowerCase()}`;
        document.getElementById('fnModalCategory').textContent = d.category || 'General Ledger';
        document.getElementById('fnModalDate').textContent = d.dateDisplay || '—';
        document.getElementById('fnModalMode').textContent = d.mode || 'Bank Transfer';
        document.getElementById('fnModalShare').textContent = `${d.share || 0}%`;
        document.getElementById('fnModalRef').textContent = d.voucher || '—';

        const typeBadge = document.getElementById('fnModalType');
        typeBadge.className = `erp-status-pill tone-${tone}`;
        typeBadge.textContent = d.typeLabel || d.type;

        const statusChip = document.getElementById('fnModalStatus');
        if (statusChip) statusChip.textContent = d.status || 'Recorded';

        const banner = document.getElementById('fnModalBanner');
        if (banner) banner.className = `fn-modal-amount-banner tone-${tone}`;

        const notesBox = document.getElementById('fnModalNotesBox');
        const notesText = document.getElementById('fnModalNotes');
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
        const row = e.target.closest('tr.fn-row');
        if (row) openDetailModal(row);
    });

    tableBody?.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
            const row = e.target.closest('tr.fn-row');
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