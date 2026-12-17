document.addEventListener('DOMContentLoaded', () => {
    const tableBody = document.querySelector('#erpModuleTable tbody');
    if (!tableBody) return;

    const allRows = Array.from(tableBody.querySelectorAll('tr.inv-row'));
    const filterBar = document.getElementById('erpStatusFilters');
    const lowStockToggle = document.getElementById('invLowStockToggle');
    const sortSelect = document.getElementById('invSortSelect');
    const searchInput = document.getElementById('erpGlobalSearch');
    const recordCountBadge = document.getElementById('erpRecordCount');
    const noMatchesBox = document.getElementById('invNoMatches');
    const resetBtn = document.getElementById('invResetFilters');

    let activeCategory = 'ALL';
    let lowStockOnly = false;

    /* 1. Animate Valuation Split Segments (Zero Inline Styles) */
    requestAnimationFrame(() => {
        document.querySelectorAll('.inv-split-seg[data-width]').forEach((seg) => {
            const pct = Math.max(0, Math.min(100, Number(seg.dataset.width) || 0));
            seg.style.width = `${pct}%`;
        });
    });

    /* 2. Combined Filter + Sort Engine */
    const applyInventoryView = () => {
        const query = (searchInput?.value || '').trim().toLowerCase();
        const sortBy = sortSelect?.value || 'default';

        const sorted = [...allRows].sort((a, b) => {
            if (sortBy === 'value_desc') return Number(b.dataset.value) - Number(a.dataset.value);
            if (sortBy === 'value_asc') return Number(a.dataset.value) - Number(b.dataset.value);
            if (sortBy === 'qty_asc') return Number(a.dataset.qty) - Number(b.dataset.qty);
            if (sortBy === 'qty_desc') return Number(b.dataset.qty) - Number(a.dataset.qty);
            if (sortBy === 'name_asc') return (a.dataset.name || '').localeCompare(b.dataset.name || '');
            return Number(a.dataset.index) - Number(b.dataset.index);
        });

        let visibleCount = 0;

        sorted.forEach((row) => {
            tableBody.appendChild(row);
            const matchesCategory = activeCategory === 'ALL' || row.dataset.category === activeCategory;
            const matchesLow = !lowStockOnly || row.dataset.low === '1';
            const matchesSearch = !query || row.textContent.toLowerCase().includes(query);
            const show = matchesCategory && matchesLow && matchesSearch;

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

    const selectCategory = (categoryKey) => {
        activeCategory = categoryKey || 'ALL';
        filterBar?.querySelectorAll('.inv-filter-chip').forEach((btn) => {
            btn.classList.toggle('active', btn.dataset.filter === activeCategory);
        });
        applyInventoryView();
    };

    filterBar?.addEventListener('click', (e) => {
        const chip = e.target.closest('.inv-filter-chip');
        if (!chip) return;
        selectCategory(chip.dataset.filter);
    });

    /* Clickable Split Bar Segments & Legend Buttons */
    document.querySelectorAll('[data-jump-category]').forEach((btn) => {
        btn.addEventListener('click', () => {
            const target = btn.dataset.jumpCategory;
            selectCategory(activeCategory === target ? 'ALL' : target);
        });
    });

    lowStockToggle?.addEventListener('click', () => {
        lowStockOnly = !lowStockOnly;
        lowStockToggle.classList.toggle('active', lowStockOnly);
        lowStockToggle.setAttribute('aria-pressed', String(lowStockOnly));
        applyInventoryView();
    });

    sortSelect?.addEventListener('change', applyInventoryView);
    searchInput?.addEventListener('input', applyInventoryView);

    resetBtn?.addEventListener('click', () => {
        lowStockOnly = false;
        lowStockToggle?.classList.remove('active');
        lowStockToggle?.setAttribute('aria-pressed', 'false');
        if (sortSelect) sortSelect.value = 'default';
        if (searchInput) searchInput.value = '';
        selectCategory('ALL');
    });

    /* 3. Row Quick-Inspect Detail Modal */
    const modalBackdrop = document.getElementById('invDetailModal');
    const modalCloseBtn = document.getElementById('invModalClose');

    const openDetailModal = (row) => {
        if (!modalBackdrop) return;
        const d = row.dataset;

        document.getElementById('invModalSku').textContent = d.sku || '';
        document.getElementById('invModalTitle').textContent = d.name || '';
        document.getElementById('invModalQty').textContent = d.qtyDisplay || '—';
        document.getElementById('invModalReorder').textContent = d.reorderDisplay || 'Not set';
        document.getElementById('invModalRate').textContent = d.unitRate || '—';
        document.getElementById('invModalValue').textContent = d.valueDisplay || '—';
        document.getElementById('invModalShare').textContent = `${d.share || 0}%`;
        document.getElementById('invModalLocation').textContent = d.location || 'Main Store';
        document.getElementById('invModalUpdated').textContent = d.updated || '—';

        const catBadge = document.getElementById('invModalCategory');
        const catTone = d.category === 'WIP' ? 'cat-purple' : (d.category === 'FINISHED' ? 'cat-amber' : '');
        catBadge.className = `inv-cat-tag ${catTone}`.trim();
        catBadge.textContent = d.categoryLabel || d.category;

        const statusBadge = document.getElementById('invModalStatus');
        statusBadge.className = `erp-status-pill tone-${d.statusTone || 'green'}`;
        statusBadge.textContent = d.statusLabel || 'In Stock';

        const healthPct = Math.max(0, Math.min(100, Number(d.health) || 0));
        document.getElementById('invModalHealthPct').textContent = `${healthPct}%`;
        const healthBar = document.getElementById('invModalHealthBar');
        healthBar.className = `progress-fill tone-${d.statusTone || 'green'}`;
        healthBar.style.width = `${healthPct}%`;

        modalBackdrop.classList.add('open');
        modalBackdrop.setAttribute('aria-hidden', 'false');
    };

    const closeDetailModal = () => {
        if (!modalBackdrop) return;
        modalBackdrop.classList.remove('open');
        modalBackdrop.setAttribute('aria-hidden', 'true');
    };

    tableBody.addEventListener('click', (e) => {
        const row = e.target.closest('tr.inv-row');
        if (row) openDetailModal(row);
    });

    tableBody.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
            const row = e.target.closest('tr.inv-row');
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