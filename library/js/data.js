// Data - Loading and Filtering

// Load data
async function loadEngrams() {
    try {
        const response = await fetch('engrams/index.csv');
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        const text = await response.text();
        allEngrams = parseCSV(text);

        if (allEngrams.length === 0) {
            document.getElementById('tableBody').innerHTML = `
                <tr>
                    <td colspan="6" class="empty-state">
                        <h2>&gt; No engrams found</h2>
                        <p>Add engrams to library/engrams/ and run:</p>
                        <code>python3 scripts/regenerate-index.py</code>
                    </td>
                </tr>
            `;
            document.getElementById('resultCount').textContent = '0';
            return;
        }

        filteredEngrams = [...allEngrams];

        populateFilters();
        sortEngrams();
        renderTable();
        updateSortIndicators();
    } catch (error) {
        console.error('Error loading engrams:', error);
        document.getElementById('tableBody').innerHTML = `
            <tr>
                <td colspan="6" class="empty-state">
                    <h2>&gt; Index not found</h2>
                    <p>Generate the index by running:</p>
                    <code>python3 scripts/regenerate-index.py</code>
                </td>
            </tr>
        `;
    }
}

// Populate filters
function populateFilters() {
    // Nationalities
    const nationalities = [...new Set(allEngrams.map(e => e.nationality).filter(n => n))].sort();
    const natSelect = document.getElementById('nationalityFilter');
    nationalities.forEach(nat => {
        const option = document.createElement('option');
        option.value = nat;
        option.textContent = nat;
        natSelect.appendChild(option);
    });

    // Organisations
    const orgs = [...new Set(allEngrams.map(e => {
        // Extract primary organisation name
        let wp = e.workplace || '';
        // Clean up variations
        if (wp.includes(';')) wp = wp.split(';')[0].trim();
        if (wp.includes('(')) wp = wp.split('(')[0].trim();
        if (wp.includes(',')) wp = wp.split(',')[0].trim();
        return wp;
    }).filter(o => o))].sort();

    const orgSelect = document.getElementById('organisationFilter');
    // Add "None" option for engrams without organisation
    const noneOption = document.createElement('option');
    noneOption.value = '__none__';
    noneOption.textContent = 'None';
    orgSelect.appendChild(noneOption);
    // Add all organisations
    orgs.forEach(org => {
        const option = document.createElement('option');
        option.value = org;
        option.textContent = org;
        orgSelect.appendChild(option);
    });

    // MBTI Types
    const mbtiTypes = [...new Set(allEngrams.map(e => e.mbti).filter(m => m))].sort();
    const mbtiSelect = document.getElementById('mbtiFilter');
    mbtiTypes.forEach(mbti => {
        const option = document.createElement('option');
        option.value = mbti;
        option.textContent = mbti;
        mbtiSelect.appendChild(option);
    });

    // EL Ratings
    const elRatings = [...new Set(allEngrams.map(e => e.el_rating).filter(r => r))].sort();
    const elSelect = document.getElementById('elRatingFilter');
    elRatings.forEach(rating => {
        const option = document.createElement('option');
        option.value = rating;
        option.textContent = rating;
        elSelect.appendChild(option);
    });
}

// Search with debouncing (300ms delay for typing)
const debouncedSearch = debounce(() => applyFilters(), 300);

function performSearch() {
    applyFilters();
}

// Apply filters
function applyFilters() {
    const searchTerm = document.getElementById('searchInput').value.toLowerCase();
    const classification = document.getElementById('classificationFilter').value;
    const sex = document.getElementById('sexFilter').value;
    const nationality = document.getElementById('nationalityFilter').value;
    const organisation = document.getElementById('organisationFilter').value;
    const mbti = document.getElementById('mbtiFilter').value;
    const elRating = document.getElementById('elRatingFilter').value;

    filteredEngrams = allEngrams.filter(engram => {
        // Search filter
        const searchMatch = !searchTerm ||
            (engram.skills && engram.skills.toLowerCase().includes(searchTerm)) ||
            engram.name.toLowerCase().includes(searchTerm) ||
            engram.role.toLowerCase().includes(searchTerm) ||
            engram.workplace.toLowerCase().includes(searchTerm) ||
            engram.residence.toLowerCase().includes(searchTerm) ||
            engram.nationality.toLowerCase().includes(searchTerm) ||
            (engram.mbti && engram.mbti.toLowerCase().includes(searchTerm));

        // Classification filter
        const classMatch = !classification || engram.classification === classification;

        // Sex filter
        const sexMatch = !sex || engram.sex === sex;

        // Nationality filter
        const natMatch = !nationality || engram.nationality === nationality;

        // Organisation filter
        const orgMatch = !organisation ||
            (organisation === '__none__' ? !engram.workplace : engram.workplace.includes(organisation));

        // MBTI filter
        const mbtiMatch = !mbti || engram.mbti === mbti;

        // EL Rating filter
        const elMatch = !elRating || engram.el_rating === elRating;

        return searchMatch && classMatch && sexMatch && natMatch && orgMatch && mbtiMatch && elMatch;
    });

    sortEngrams();
    renderTable();
}
