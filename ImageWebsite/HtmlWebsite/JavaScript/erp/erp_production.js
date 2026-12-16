document.addEventListener('DOMContentLoaded', () => {
    const tableBody = document.querySelector('#erpModuleTable tbody');
    if (!tableBody) return;

    const rows = Array.from(tableBody.querySelectorAll('tr'));
    const filterBar = document.getElementById('erpStatusFilters');
    const searchInput = document.getElementById('erpGlobalSearch');
    const recordCountBadge = document.getElementById('erpRecordCount');
    let activeStatus = 'ALL';

    const applyProductionFilters = () => {
        const query = (searchInput?.value || '').trim().toLowerCase();
        let visibleCount = 0;

        rows.forEach((row) => {
            const matchesSearch = !query || row.textContent.toLowerCase().includes(query);
            const matchesStatus = activeStatus === 'ALL' || row.dataset.status === activeStatus;
            const show = matchesSearch && matchesStatus;

            row.style.display = show ? '' : 'none';
            if (show) visibleCount += 1;
        });

        if (recordCountBadge) {
            recordCountBadge.textContent = `${visibleCount} Record${visibleCount === 1 ? '' : 's'}`;
        }
    };

    filterBar?.addEventListener('click', (e) => {
        const chip = e.target.closest('.erp-filter-chip');
        if (!chip) return;

        filterBar.querySelectorAll('.erp-filter-chip').forEach((btn) => {
            btn.classList.remove('active');
        });
        chip.classList.add('active');
        activeStatus = chip.dataset.filter || 'ALL';
        applyProductionFilters();
    });

    searchInput?.addEventListener('input', applyProductionFilters);
});