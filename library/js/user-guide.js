// User Guide - Tab Switching and User Guide Loading

let userGuideLoaded = false;
let userGuideCache = {};

function switchTab(tabName) {
    // Update tab buttons
    document.querySelectorAll('.detail-tab').forEach(tab => {
        tab.classList.remove('active');
        if (tab.dataset.tab === tabName) {
            tab.classList.add('active');
        }
    });

    // Update tab content
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });

    if (tabName === 'profile') {
        document.getElementById('profileTab').classList.add('active');
    } else if (tabName === 'user-guide') {
        document.getElementById('userGuideTab').classList.add('active');
        // Load user guide if not already loaded
        const guideTab = document.querySelector('.detail-tab[data-tab="user-guide"]');
        if (guideTab && !userGuideLoaded) {
            loadUserGuide(guideTab.dataset.path, guideTab.dataset.name);
        }
    }
}

async function loadUserGuide(path, name) {
    const container = document.getElementById('userGuideTab');

    // Check cache
    if (userGuideCache[path]) {
        container.innerHTML = userGuideCache[path];
        userGuideLoaded = true;
        return;
    }

    try {
        const resp = await fetch(path);
        if (!resp.ok) throw new Error('Not found');
        const text = await resp.text();

        // Parse markdown to HTML
        let htmlContent = marked.parse(text);

        // Remove the redundant header sections (USER MANUAL, Working with X, Profile Foundation)
        // These are already shown in guide-header
        // Create a temporary container to manipulate the HTML
        const tempDiv = document.createElement('div');
        tempDiv.innerHTML = htmlContent;

        // Remove first h1 (USER MANUAL)
        const h1 = tempDiv.querySelector('h1');
        if (h1) h1.remove();

        // Remove first h2 (Working with X) and subsequent p (Created date) and hr
        let firstH2 = tempDiv.querySelector('h2');
        if (firstH2 && firstH2.textContent.includes('Working with')) {
            let next = firstH2.nextElementSibling;
            firstH2.remove();
            // Remove Created date paragraph
            if (next && next.tagName === 'P') {
                let nextNext = next.nextElementSibling;
                next.remove();
                next = nextNext;
            }
            // Remove hr
            if (next && next.tagName === 'HR') {
                let nextNext = next.nextElementSibling;
                next.remove();
                next = nextNext;
            }
        }

        // Remove Profile Foundation section
        const profileH2 = tempDiv.querySelector('h2');
        if (profileH2 && profileH2.textContent.includes('Profile Foundation')) {
            let next = profileH2.nextElementSibling;
            profileH2.remove();
            // Remove all p elements until hr
            while (next && next.tagName !== 'HR' && next.tagName !== 'H2') {
                let nextNext = next.nextElementSibling;
                next.remove();
                next = nextNext;
            }
            // Remove the hr after Profile Foundation
            if (next && next.tagName === 'HR') {
                next.remove();
            }
        }

        htmlContent = tempDiv.innerHTML;

        // Extract psychometric info from markdown for header
        const mbtiMatch = text.match(/\*\*MBTI:\*\*\s*([^\|]+)/);
        const enneagramMatch = text.match(/\*\*Enneagram:\*\*\s*Type\s*([^\n]+)/);
        const strengthsMatch = text.match(/\*\*Top Strengths:\*\*\s*([^\n]+)/);
        const modelMatch = text.match(/\*Psychometric model:\s*([^*\n]+)\*/);

        const mbti = mbtiMatch ? mbtiMatch[1].trim() : '';
        const enneagram = enneagramMatch ? enneagramMatch[1].trim() : '';
        const strengths = strengthsMatch ? strengthsMatch[1].trim() : '';
        const psychModel = modelMatch ? modelMatch[1].trim() : '';

        const guideHtml = `
            <div class="user-guide-header">
                <div class="cv-section-title">Psychometric Profile</div>
                <div class="user-guide-header-grid">
                    ${mbti ? `<div class="user-guide-header-card"><span class="user-guide-header-label">MBTI</span><span class="user-guide-header-value">${mbti}</span></div>` : ''}
                    ${enneagram ? `<div class="user-guide-header-card"><span class="user-guide-header-label">Enneagram</span><span class="user-guide-header-value">${enneagram}</span></div>` : ''}
                    ${strengths ? `<div class="user-guide-header-card"><span class="user-guide-header-label">Top Strengths</span><span class="user-guide-header-value">${strengths}</span></div>` : ''}
                </div>
                ${psychModel ? `<div class="user-guide-header-footer">Psychometric model: ${escapeHtml(psychModel)}</div>` : ''}
            </div>
            <div class="user-guide-content">
                ${htmlContent}
            </div>
            <div class="user-guide-footer">
                <button class="download-btn" onclick="downloadFile('${path}', '${name.replace(/'/g, "\\'")} - User Guide.md')">
                    <span class="file-icon">↓</span> Download User Guide
                </button>
            </div>
        `;

        container.innerHTML = guideHtml;
        userGuideCache[path] = guideHtml;
        userGuideLoaded = true;

    } catch (error) {
        container.innerHTML = `
            <div class="user-guide-empty">
                <h3>&gt; User Guide Not Available</h3>
                <p>No user guide has been generated for this engram yet.</p>
            </div>
        `;
    }
}

// Reset user guide state when switching to a new engram
function resetUserGuideState() {
    userGuideLoaded = false;
}
