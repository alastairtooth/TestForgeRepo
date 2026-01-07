// App - Event Listeners and Initialization

// Close viewer on escape key
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        closeFileViewer();
        closeImageLightbox();
    }
});

// Header navigation - return to list view
addListener('headerLogo', 'click', showListView);
addListener('headerLogo', 'keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        showListView();
    }
});
addListener('headerTitle', 'click', showListView);
addListener('headerTitle', 'keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        showListView();
    }
});

// Search functionality
addListener('searchBtn', 'click', performSearch);
addListener('searchInput', 'keyup', (e) => {
    if (e.key === 'Enter') {
        performSearch();
    } else {
        debouncedSearch();
    }
});

// Filter dropdowns - use event delegation
addListener('.filters', 'change', (e) => {
    if (e.target.classList.contains('filter-select')) {
        applyFilters();
    }
}, false);

// Table header sorting - event delegation
addListener('#engramTable thead', 'click', (e) => {
    const th = e.target.closest('th[data-sort]');
    if (th) {
        sortTable(th.dataset.sort);
    }
}, false);
addListener('#engramTable thead', 'keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
        const th = e.target.closest('th[data-sort]');
        if (th) {
            e.preventDefault();
            sortTable(th.dataset.sort);
        }
    }
}, false);

// Table row clicks - event delegation for dynamically rendered rows
addListener('tableBody', 'click', (e) => {
    const row = e.target.closest('tr.clickable-row');
    if (row) {
        showDetailView(row.dataset.slug, row.dataset.classification);
    }
});
addListener('tableBody', 'keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
        const row = e.target.closest('tr.clickable-row');
        if (row) {
            e.preventDefault();
            showDetailView(row.dataset.slug, row.dataset.classification);
        }
    }
});

// Back button
addListener('backBtn', 'click', showListView);

// Tab switching - event delegation since tabs are dynamically rendered
addListener('cvContent', 'click', (e) => {
    const tab = e.target.closest('.detail-tab');
    if (tab && tab.dataset.tab) {
        switchTab(tab.dataset.tab);
    }
});

// File viewer modal - close on overlay click
addListener('fileViewerOverlay', 'click', (e) => {
    if (e.target.id === 'fileViewerOverlay') {
        closeFileViewer();
    }
});
addListener('copyBtn', 'click', copyFileContent);
addListener('closeViewerBtn', 'click', closeFileViewer);

// Image lightbox - close on overlay click
addListener('imageLightbox', 'click', (e) => {
    if (e.target.id === 'imageLightbox') {
        closeImageLightbox();
    }
});
addListener('closeLightboxBtn', 'click', closeImageLightbox);

// Initialize
loadEngrams();
