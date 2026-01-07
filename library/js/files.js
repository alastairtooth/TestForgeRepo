// Files - File Viewer Functions

async function viewFile(path, name) {
    const overlay = document.getElementById('fileViewerOverlay');
    const title = document.getElementById('fileViewerTitle');
    const content = document.getElementById('fileViewerContent');

    title.textContent = name;
    content.textContent = 'Loading...';
    content.className = 'file-viewer-content';
    overlay.classList.add('active');

    try {
        const resp = await fetch(path);
        const text = await resp.text();

        // Check if JSON for syntax highlighting
        if (path.endsWith('.engram') || path.endsWith('.json')) {
            try {
                const parsed = JSON.parse(text);
                content.textContent = JSON.stringify(parsed, null, 2);
                content.classList.add('json');
            } catch {
                content.textContent = text;
            }
        } else if (path.endsWith('.md')) {
            // Render markdown as HTML
            content.innerHTML = marked.parse(text);
            content.classList.add('markdown');
        } else {
            content.textContent = text;
        }
    } catch (error) {
        content.textContent = 'Error loading file: ' + error.message;
    }
}

function closeFileViewer() {
    document.getElementById('fileViewerOverlay').classList.remove('active');
    // Reset content and copy button
    const content = document.getElementById('fileViewerContent');
    content.textContent = '';
    content.innerHTML = '';
    content.className = 'file-viewer-content';
    const copyBtn = document.getElementById('copyBtn');
    copyBtn.textContent = '⎘ Copy';
    copyBtn.classList.remove('copied');
}

async function copyFileContent() {
    const content = document.getElementById('fileViewerContent').textContent;
    const copyBtn = document.getElementById('copyBtn');

    try {
        await navigator.clipboard.writeText(content);
        copyBtn.textContent = '✓ Copied';
        copyBtn.classList.add('copied');

        // Reset after 2 seconds
        setTimeout(() => {
            copyBtn.textContent = '⎘ Copy';
            copyBtn.classList.remove('copied');
        }, 2000);
    } catch (err) {
        copyBtn.textContent = '✕ Failed';
        setTimeout(() => {
            copyBtn.textContent = '⎘ Copy';
        }, 2000);
    }
}

function downloadFile(path, name) {
    const a = document.createElement('a');
    a.href = path;
    a.download = name;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
}
