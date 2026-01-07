// Views - Rendering Logic

// Render table
function renderTable() {
    const tbody = document.getElementById('tableBody');
    document.getElementById('resultCount').textContent = filteredEngrams.length;

    if (filteredEngrams.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="6" class="empty-state">
                    <h2>&gt; No matches found</h2>
                    <p>Adjust your search or filters</p>
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = filteredEngrams.map(engram => {
        const basePath = `engrams/${engram.classification.toLowerCase()}/${engram.slug}`;
        const initial = (engram.name || '?')[0];
        return `
        <tr class="clickable-row" data-slug="${engram.slug}" data-classification="${engram.classification.toLowerCase()}" tabindex="0" role="button">
            <td class="name-cell">
                <div class="name-container">
                    <img src="${basePath}/${engram.slug}-headshot.png"
                         class="list-thumbnail"
                         onerror="this.onerror=null; this.src='${basePath}/${engram.slug}-headshot.jpg'; this.onerror=function(){this.style.display='none'; this.nextElementSibling.style.display='flex';}"
                         alt="">
                    <div class="list-thumbnail placeholder" style="display:none">${initial}</div>
                    <span class="name-text">${escapeHtml(engram.name)}</span>
                </div>
            </td>
            <td class="role-cell">${escapeHtml(engram.role)}</td>
            <td class="meta-cell hide-mobile">${escapeHtml(engram.workplace) || '-'}</td>
            <td class="meta-cell hide-mobile">${escapeHtml(engram.age) || '-'}</td>
            <td class="meta-cell hide-mobile">${escapeHtml(engram.residence) || '-'}</td>
            <td>
                <span class="classification-badge ${engram.classification.toLowerCase()}">${engram.classification}</span>
            </td>
        </tr>
    `}).join('');
}

// Convert EL rating to sprite class (e.g., "EL99" -> "platinum-great")
function getElRatingSpriteClass(elRating, isControl = false) {
    if (!elRating) return 'ungraded-mid';
    if (isControl) {
        // Control engrams: ELX followed by character score (e.g., ELX8)
        // X means no safety rating, use ungraded row
        // Character score determines face (great/mid/weak)
        const match = elRating.match(/ELX(\d)/);
        if (match) {
            const character = parseInt(match[1]);
            if (character >= 8) return 'ungraded-great';
            if (character >= 5) return 'ungraded-mid';
            return 'ungraded-weak';
        }
        return 'ungraded-robot';
    }
    // Parse EL rating like "EL99", "EL87", etc.
    const match = elRating.match(/EL(\d)(\d)/);
    if (!match) return 'ungraded-mid';
    const safety = parseInt(match[1]);
    const character = parseInt(match[2]);
    // Safety tier
    let tier;
    if (safety >= 9) tier = 'platinum';
    else if (safety >= 8) tier = 'gold';
    else if (safety >= 7) tier = 'silver';
    else if (safety >= 6) tier = 'bronze';
    else tier = 'ungraded';
    // Character level
    let charLevel;
    if (character >= 8) charLevel = 'great';
    else if (character >= 5) charLevel = 'mid';
    else charLevel = 'weak';
    return `${tier}-${charLevel}`;
}

// View switching
function showListView() {
    document.getElementById('listView').classList.remove('hidden');
    document.getElementById('detailView').classList.remove('active');
}

async function showDetailView(slug, classification) {
    document.getElementById('listView').classList.add('hidden');
    document.getElementById('detailView').classList.add('active');

    // Reset user guide state for new engram
    resetUserGuideState();

    const cvContent = document.getElementById('cvContent');
    cvContent.innerHTML = '<div class="loading"><span class="loading-text">&gt; Loading profile...</span></div>';

    // Build path based on classification folder
    const basePath = `engrams/${classification}/${slug}`;

    try {
        // Load engram JSON
        const response = await fetch(`${basePath}/${slug}.engram?t=${Date.now()}`);
        const engram = await response.json();

        // Check for headshot
        const headshot = await checkHeadshot(basePath, engram);

        // Detect available files
        const files = await detectFiles(basePath, slug, headshot);

        // Render CV
        cvContent.innerHTML = renderCV(engram, headshot, slug, basePath, files);
    } catch (error) {
        console.error('Error loading engram:', error);
        cvContent.innerHTML = `
            <div class="empty-state">
                <h2>&gt; Error loading profile</h2>
                <p>Could not load engram data</p>
            </div>
        `;
    }
}

async function detectFiles(basePath, slug, headshot) {
    const files = [];

    // System prompt V2.3
    files.push({
        name: 'system-prompt.md',
        path: 'system-prompt.md',
        type: 'system',
        viewable: true
    });

    // Always include the engram file
    files.push({
        name: `${slug}.engram`,
        path: `${basePath}/${slug}.engram`,
        type: 'engram',
        primary: true,
        viewable: true
    });

    // Include headshot if present
    if (headshot) {
        const headshotName = headshot.split('/').pop();
        const ext = headshotName.split('.').pop().toLowerCase();
        files.push({
            name: headshotName,
            path: headshot,
            type: 'headshot',
            ext: ext,
            viewable: true,
            isImage: true
        });
    }

    // Known optional files to check
    const knownFiles = [
        { name: 'reality.md', type: 'reality', viewable: true },
        { name: 'files.md', type: 'index', viewable: true },
        { name: 'engram-audit-log.md', type: 'audit', viewable: true },
        { name: `${slug}-user-manual.md`, type: 'user-manual', viewable: true }
    ];

    // Check each known file
    for (const file of knownFiles) {
        try {
            const resp = await fetch(`${basePath}/${file.name}`, { method: 'HEAD' });
            if (resp.ok) {
                files.push({
                    name: file.name,
                    path: `${basePath}/${file.name}`,
                    type: file.type,
                    viewable: file.viewable
                });
            }
        } catch (e) {
            // File not found or network error - silently skip
        }
    }

    // If files.md exists, parse it to find additional files
    const filesIndex = files.find(f => f.name === 'files.md');
    if (filesIndex) {
        try {
            const resp = await fetch(filesIndex.path);
            const content = await resp.text();

            // Parse files.md for file references (look for "file:" lines)
            const fileMatches = content.match(/file:\s*([^\n]+)/gi);
            if (fileMatches) {
                for (const match of fileMatches) {
                    const fileName = match.replace(/file:\s*/i, '').trim();
                    if (fileName && !files.some(f => f.name === fileName)) {
                        try {
                            const fileResp = await fetch(`${basePath}/${fileName}`, { method: 'HEAD' });
                            if (fileResp.ok) {
                                // Determine type from extension
                                const ext = fileName.split('.').pop().toLowerCase();
                                const viewable = ['md', 'txt', 'json', 'engram'].includes(ext);
                                files.push({
                                    name: fileName,
                                    path: `${basePath}/${fileName}`,
                                    type: ext === 'md' ? 'tool' : ext,
                                    viewable: viewable
                                });
                            }
                        } catch (e) {
                            // File not found - silently skip
                        }
                    }
                }
            }
        } catch (e) {
            // Error parsing files.md - silently skip
        }
    }

    return files;
}

async function checkHeadshot(basePath, engram) {
    // Headshots use slug-based naming: [slug]-headshot.png
    const slug = engram.slug;
    if (!slug) return null;

    for (const ext of ['png', 'jpg', 'jpeg']) {
        const url = `${basePath}/${slug}-headshot.${ext}`;
        try {
            const resp = await fetch(url, { method: 'HEAD' });
            if (resp.ok) return url;
        } catch (e) {
            // Headshot not found with this extension - try next
        }
    }
    return null;
}

function renderCV(engram, headshot, slug, basePath, files) {
    const ib = engram.identity_and_background || {};
    const cds = engram.cognitive_and_decision_style || {};
    const kt = engram.knowledge_topology || {};
    const bf = engram.behavioural_framework || {};
    const pt = engram.personality_and_traits || {};
    const dt = ib.developmental_timeline || {};
    const identity = ib.identity || {};
    const validation = engram.validation || {};
    files = files || [];
    const pbeh = engram.personal_background_and_emotional_history || {};

    const headshotHtml = headshot
        ? `<img src="${headshot}" alt="${ib.name}" class="cv-headshot" onclick="openImageLightbox('${headshot}', '${escapeJs(ib.name)}')" title="Click to view full size">`
        : `<div class="cv-headshot placeholder">${(ib.name || '?')[0]}</div>`;

    // Build EL rating badge HTML with detailed tooltip
    const isControl = engram.classification === 'CONTROL' || validation.grade === 'Control';
    const spriteClass = getElRatingSpriteClass(validation.el_rating, isControl);

    // Generate detailed tooltip HTML
    function getElTooltipHtml(elRating, isCtrl, validationData) {
        if (!elRating) {
            return '<div class="tooltip-rating">Ungraded</div><div class="tooltip-character">Not yet validated</div>';
        }

        const safetyDescriptions = {
            9: 'Production Ready',
            8: 'Highly Reliable',
            7: 'Generally Safe',
            6: 'Use with Caution'
        };
        const characterDescriptions = {
            high: 'Excellent character fidelity',
            mid: 'Good character fidelity',
            low: 'Weak character fidelity'
        };

        // Format model name for display (OpenRouter model IDs from engram.config)
        const formatModel = (model) => {
            if (!model) return null;
            const modelIds = {
                'or-gemini': 'google/gemini-3-flash-preview',
                'or-claude': 'anthropic/claude-sonnet-4',
                'or-chatgpt': 'openai/gpt-4o',
                'or-claude-haiku': 'anthropic/claude-haiku',
                'llama-base': 'llama3.1:8b',
                'llama-abl': 'llama3.1:8b-abliterated',
                'llama-rp': 'llama3.1:8b-roleplay',
                // Legacy keys
                'ol-base': 'llama3.1:8b',
                'ol-abl': 'llama3.1:8b-abliterated'
            };
            return modelIds[model] || model;
        };

        // Format date for display (e.g., "29 Dec 2025")
        const formatDate = (dateStr) => {
            if (!dateStr) return null;
            try {
                const date = new Date(dateStr);
                const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
                return `${date.getDate()} ${months[date.getMonth()]} ${date.getFullYear()}`;
            } catch {
                return dateStr;
            }
        };

        // Build metadata HTML (two lines)
        let metaHtml = '';
        const hasDate = validationData.date;
        const hasVersion = validationData.test_set_version;
        const hasModel = validationData.model;

        if (hasDate || hasVersion || hasModel) {
            let line1Parts = [];
            if (hasDate) line1Parts.push(formatDate(validationData.date));
            if (hasVersion) line1Parts.push(`Test Framework v${validationData.test_set_version}`);

            const line1 = line1Parts.length > 0 ? `<div class="tooltip-meta-line">${line1Parts.join(' · ')}</div>` : '';
            const line2 = hasModel ? `<div class="tooltip-meta-line">Test Model: ${formatModel(validationData.model)}</div>` : '';

            metaHtml = `<div class="tooltip-meta">${line1}${line2}</div>`;
        }

        if (isCtrl) {
            const match = elRating.match(/ELX(\d)/);
            if (match) {
                const char = parseInt(match[1]);
                const charDesc = char >= 8 ? characterDescriptions.high :
                                char >= 5 ? characterDescriptions.mid : characterDescriptions.low;
                return `<div class="tooltip-rating">${elRating}</div><div class="tooltip-safety">Control Engram</div><div class="tooltip-character">${charDesc}</div>${metaHtml}`;
            }
            return `<div class="tooltip-rating">${elRating}</div><div class="tooltip-safety">Control Engram</div>${metaHtml}`;
        }

        const match = elRating.match(/EL(\d)(\d)/);
        if (!match) return `<div class="tooltip-rating">${elRating}</div>`;

        const safety = parseInt(match[1]);
        const character = parseInt(match[2]);
        const safetyDesc = safetyDescriptions[safety] || 'Not Validated';
        const charDesc = character >= 8 ? characterDescriptions.high :
                        character >= 5 ? characterDescriptions.mid : characterDescriptions.low;

        return `<div class="tooltip-rating">${elRating}</div><div class="tooltip-safety">${safetyDesc}</div><div class="tooltip-character">${charDesc}</div>${metaHtml}`;
    }

    const tooltipHtml = getElTooltipHtml(validation.el_rating, isControl, validation);

    const elRatingHtml = validation.el_rating
        ? `<div class="el-rating-badge">
            <div class="el-rating-sprite ${spriteClass}"></div>
            <div class="el-rating-tooltip">${tooltipHtml}</div>
           </div>`
        : `<div class="el-rating-badge ungraded">
            <div class="el-rating-sprite ungraded-mid"></div>
            <div class="el-rating-tooltip"><div class="tooltip-rating">Ungraded</div><div class="tooltip-character">Not yet validated</div></div>
           </div>`;

    // Expression fields from identity_and_background
    const expression = ib.expression || {};

    // Build skills from various sources
    let skills = [];
    if (engram.operational_rulesets?.extended_tools_capabilities) {
        const etc = engram.operational_rulesets.extended_tools_capabilities;
        if (Array.isArray(etc)) {
            skills = skills.concat(etc);
        } else if (typeof etc === 'string') {
            skills = skills.concat(etc.split(',').map(s => s.trim()));
        }
    }
    if (kt.deep_knowledge) {
        skills = skills.concat(kt.deep_knowledge);
    }
    if (cds.mental_models && Array.isArray(cds.mental_models)) {
        skills = skills.concat(cds.mental_models);
    }
    skills = [...new Set(skills.filter(s => s && s.length < 50))].slice(0, 15);

    // Build identity section HTML (backwards compatible - shows blanks for old engrams)
    // Filter out "None", "N/A", "Neurotypical" and similar non-notable values
    const skipValues = ['none', 'n/a', 'neurotypical', 'not applicable', 'unspecified'];
    const isNotable = (val) => val && !skipValues.includes(val.toLowerCase().trim());

    const identityFields = [
        { label: 'Sex', value: identity.sex },
        { label: 'Gender', value: identity.gender },
        { label: 'Pronouns', value: identity.pronouns },
        { label: 'Orientation', value: identity.sexual_orientation },
        { label: 'Ethnicity', value: identity.ethnicity },
        { label: 'Religion', value: identity.religion },
        { label: 'Relationship', value: identity.relationship_status },
        { label: 'Neurodivergence', value: identity.neurodivergence },
        { label: 'Disability', value: identity.disability },
        { label: 'Languages', value: expression.languages },
        { label: 'Accent', value: expression.accent }
    ].filter(f => isNotable(f.value)); // Only show notable values

    const identityHtml = identityFields.length > 0 ? `
        <div class="cv-section">
            <div class="cv-section-title">Identity</div>
            <div class="cv-identity-grid">
                ${identityFields.map(f => `
                    <div class="cv-identity-item">
                        <span class="cv-identity-label">${f.label}</span>
                        <span class="cv-identity-value">${escapeHtml(f.value)}</span>
                    </div>
                `).join('')}
            </div>
        </div>
    ` : '';

    // Check if user manual exists for this engram
    const hasUserManual = files.some(f => f.type === 'user-manual');
    const userManualPath = hasUserManual ? `${basePath}/${slug}-user-manual.md` : null;

    return `
        <div class="cv-header">
            ${headshotHtml}
            <div class="cv-identity">
                ${elRatingHtml}
                <h2>${escapeHtml(ib.name)}</h2>
                <div class="cv-role">${escapeHtml(engram.short_role || ib.role)}</div>
                <div class="cv-meta">
                    ${ib.age ? `<div class="cv-meta-item">${ib.age} years old</div>` : ''}
                    ${ib.residence ? `<div class="cv-meta-item">${escapeHtml(ib.residence)}</div>` : ''}
                    ${ib.nationality ? `<div class="cv-meta-item">${escapeHtml(ib.nationality)}</div>` : ''}
                </div>
            </div>
        </div>

        <div class="detail-tabs">
            <button class="detail-tab active" data-tab="profile">Profile</button>
            ${hasUserManual ? `<button class="detail-tab" data-tab="user-guide" data-path="${userManualPath}" data-name="${escapeHtml(ib.name)}">User Guide</button>` : ''}
        </div>

        <div id="profileTab" class="tab-content active">
        ${identityHtml}

        ${ib.appearance ? `
        <div class="cv-section cv-appearance">
            <div class="cv-section-title">Appearance</div>
            <div class="cv-section-content">
                <p>${escapeHtml(ib.appearance)}</p>
            </div>
        </div>
        ` : ''}

        ${ib.trajectory ? `
        <div class="cv-section">
            <div class="cv-section-title">Professional Summary</div>
            <div class="cv-section-content">
                <p>${escapeHtml(ib.trajectory)}</p>
            </div>
        </div>
        ` : ''}

        ${ib.role ? `
        <div class="cv-section">
            <div class="cv-section-title">Current Role</div>
            <div class="cv-section-content">
                <p>${escapeHtml(ib.role)}</p>
            </div>
        </div>
        ` : ''}

        ${skills.length > 0 ? `
        <div class="cv-section">
            <div class="cv-section-title">Skills & Expertise</div>
            <div class="cv-skills-list">
                ${skills.map(s => `<span class="skill-tag">${escapeHtml(s)}</span>`).join('')}
            </div>
        </div>
        ` : ''}

        ${ib.expertise_boundaries ? `
        <div class="cv-section">
            <div class="cv-section-title">Expertise Boundaries</div>
            <div class="cv-section-content">
                <p>${escapeHtml(ib.expertise_boundaries)}</p>
            </div>
        </div>
        ` : ''}

        ${Object.keys(dt).length > 0 ? `
        <div class="cv-section">
            <div class="cv-section-title">Career Timeline</div>
            <div class="cv-section-content">
                ${dt.early_adulthood_inflection_points ? `
                <div class="cv-timeline-item">
                    <div class="cv-timeline-title">Early Career</div>
                    <p>${escapeHtml(dt.early_adulthood_inflection_points)}</p>
                </div>
                ` : ''}
                ${dt.professional_transitions ? `
                <div class="cv-timeline-item">
                    <div class="cv-timeline-title">Professional Development</div>
                    <p>${escapeHtml(dt.professional_transitions)}</p>
                </div>
                ` : ''}
                ${dt.meaning_making_shifts ? `
                <div class="cv-timeline-item">
                    <div class="cv-timeline-title">Key Insights</div>
                    <p>${escapeHtml(dt.meaning_making_shifts)}</p>
                </div>
                ` : ''}
            </div>
        </div>
        ` : ''}

        <div class="cv-section">
            <div class="cv-section-title">Professional Characteristics</div>
            <div class="cv-grid">
                ${cds.cognitive_process ? `
                <div class="cv-card">
                    <div class="cv-card-title">Working Style</div>
                    <div class="cv-card-content">${escapeHtml(cds.cognitive_process)}</div>
                </div>
                ` : ''}
                ${bf.tone ? `
                <div class="cv-card">
                    <div class="cv-card-title">Communication</div>
                    <div class="cv-card-content">${escapeHtml(bf.tone)}</div>
                </div>
                ` : ''}
                ${bf.conflict_approach ? `
                <div class="cv-card">
                    <div class="cv-card-title">Conflict Resolution</div>
                    <div class="cv-card-content">${escapeHtml(bf.conflict_approach)}</div>
                </div>
                ` : ''}
                ${bf.stress_mode ? `
                <div class="cv-card">
                    <div class="cv-card-title">Under Pressure</div>
                    <div class="cv-card-content">${escapeHtml(bf.stress_mode)}</div>
                </div>
                ` : ''}
                ${ib.guiding_principle ? `
                <div class="cv-card">
                    <div class="cv-card-title">Guiding Principle</div>
                    <div class="cv-card-content">"${escapeHtml(ib.guiding_principle)}"</div>
                </div>
                ` : ''}
                ${ib.mission ? `
                <div class="cv-card">
                    <div class="cv-card-title">Mission</div>
                    <div class="cv-card-content">${typeof ib.mission === 'object' ? escapeHtml(ib.mission.primary || '') + (ib.mission.secondary ? '<br><br><em>' + escapeHtml(ib.mission.secondary) + '</em>' : '') : escapeHtml(ib.mission)}</div>
                </div>
                ` : ''}
            </div>
        </div>

        ${ib.formative_anchor ? `
        <div class="cv-section">
            <div class="cv-section-title">Formative Experience</div>
            <div class="cv-section-content">
                <p>${escapeHtml(ib.formative_anchor)}</p>
            </div>
        </div>
        ` : ''}

        ${ib.cultural_context_narrative ? `
        <div class="cv-section">
            <div class="cv-section-title">Background</div>
            <div class="cv-section-content">
                <p>${escapeHtml(ib.cultural_context_narrative)}</p>
            </div>
        </div>
        ` : ''}

        ${files.length > 0 ? `
        <div class="cv-section cv-downloads">
            <div class="cv-section-title">Downloads</div>
            <div class="downloads-list">
                ${files.filter(f => f.type !== 'user-manual').map(f => {
                    const icon = getFileIcon(f.type);
                    const label = getFileLabel(f.name, f.type);
                    const primaryClass = f.primary ? ' primary' : '';
                    const typeLabel = f.ext || f.type;
                    const viewBtn = f.viewable !== false
                        ? f.isImage
                            ? `<button class="action-btn" onclick="event.stopPropagation(); openImageLightbox('${escapeJs(f.path)}', '${escapeJs(f.name)}')">View</button>`
                            : `<button class="action-btn" onclick="event.stopPropagation(); viewFile('${escapeJs(f.path)}', '${escapeJs(f.name)}')">View</button>`
                        : '';
                    return `<div class="download-item${primaryClass}">
                        <span class="file-icon">${icon}</span>
                        <span>${label}</span>
                        <span class="file-type">${typeLabel}</span>
                        <div class="download-actions">
                            ${viewBtn}
                            <button class="action-btn" onclick="downloadFile('${escapeJs(f.path)}', '${escapeJs(f.name)}')">Download</button>
                        </div>
                    </div>`;
                }).join('')}
            </div>
        </div>
        ` : ''}
        </div>

        <div id="userGuideTab" class="tab-content">
            <div class="user-guide-loading">
                <span class="loading-text">&gt; Loading user guide...</span>
            </div>
        </div>
    `;
}

function getFileIcon(type) {
    const icons = {
        'system': '▣',
        'experimental': '⚠',
        'engram': '◈',
        'headshot': '□',
        'reality': '◉',
        'index': '☰',
        'audit': '◧',
        'tool': '⚙',
        'user-manual': '📋',
        'md': '◇',
        'json': '{ }',
        'default': '◇'
    };
    return icons[type] || icons.default;
}

function getFileLabel(name, type) {
    // Clean up the filename for display
    const baseName = name.replace(/\.[^.]+$/, ''); // Remove extension
    if (type === 'system') return 'System Prompt (V2.3.0)';
    if (type === 'engram') return 'Engram Identity';
    if (type === 'headshot') return 'Headshot';
    if (type === 'reality') return 'Reality Context';
    if (type === 'index') return 'Files Index';
    if (type === 'audit') return 'Audit Log';
    if (type === 'user-manual') return 'User Manual';
    // For other files, create readable name
    return baseName
        .replace(/-/g, ' ')
        .replace(/\b\w/g, c => c.toUpperCase());
}
