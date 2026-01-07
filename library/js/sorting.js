// Sorting - Table Sort Logic

function sortTable(column) {
    if (currentSort.column === column) {
        currentSort.ascending = !currentSort.ascending;
    } else {
        currentSort.column = column;
        currentSort.ascending = true;
    }

    sortEngrams();
    renderTable();
    updateSortIndicators();
}

function sortEngrams() {
    const col = currentSort.column;
    const asc = currentSort.ascending;

    filteredEngrams.sort((a, b) => {
        let valA = a[col] || '';
        let valB = b[col] || '';

        if (col === 'age') {
            valA = parseInt(valA) || 0;
            valB = parseInt(valB) || 0;
            return asc ? valA - valB : valB - valA;
        }

        valA = valA.toLowerCase();
        valB = valB.toLowerCase();

        if (valA < valB) return asc ? -1 : 1;
        if (valA > valB) return asc ? 1 : -1;
        return 0;
    });
}

function updateSortIndicators() {
    const headers = document.querySelectorAll('th');
    headers.forEach(th => {
        th.classList.remove('sorted');
        const indicator = th.querySelector('.sort-indicator');
        if (indicator) {
            indicator.innerHTML = '&#9650;';
        }
    });

    const sortedHeader = document.querySelector(`th:nth-child(${getColumnIndex(currentSort.column) + 1})`);
    if (sortedHeader) {
        sortedHeader.classList.add('sorted');
        const indicator = sortedHeader.querySelector('.sort-indicator');
        if (indicator) {
            indicator.innerHTML = currentSort.ascending ? '&#9650;' : '&#9660;';
        }
    }
}

function getColumnIndex(column) {
    const columns = ['name', 'role', 'workplace', 'age', 'residence', 'classification'];
    return columns.indexOf(column);
}
