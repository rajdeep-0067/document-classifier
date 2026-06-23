// Global State
let activeTab = 'classify';
let activeResultTab = 'explanation';
let datasetData = null;
let activeDatasetClass = 'Invoice';

// Initialization
document.addEventListener('DOMContentLoaded', () => {
    setupDragAndDrop();
    loadMetrics();
    loadDataset();
});

// Tab Switching
function switchTab(tabId) {
    // Update Nav Buttons
    document.querySelectorAll('.nav-tab').forEach(tab => tab.classList.remove('active'));
    document.getElementById(`tab-${tabId}`).classList.add('active');
    
    // Update Sections
    document.querySelectorAll('.section-content').forEach(sec => sec.classList.remove('active'));
    document.getElementById(`section-${tabId}`).classList.add('active');
    
    activeTab = tabId;
    
    // Refresh lists or metrics when switching
    if (tabId === 'metrics') {
        loadMetrics();
    } else if (tabId === 'dataset') {
        loadDataset();
    }
}

// Result Tab Switching
function switchResultTab(tabId) {
    document.querySelectorAll('.result-tab-btn').forEach(btn => btn.classList.remove('active'));
    document.getElementById(`res-tab-${tabId}`).classList.add('active');
    
    document.querySelectorAll('.result-tab-content').forEach(c => c.classList.remove('active'));
    document.getElementById(`res-content-${tabId}`).classList.add('active');
    
    activeResultTab = tabId;
}

// Drag & Drop Setup
function setupDragAndDrop() {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    
    dropZone.addEventListener('click', () => fileInput.click());
    
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('drag-over');
    });
    
    ['dragleave', 'dragend'].forEach(type => {
        dropZone.addEventListener(type, () => dropZone.classList.remove('drag-over'));
    });
    
    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('drag-over');
        if (e.dataTransfer.files.length) {
            handleFileUpload(e.dataTransfer.files[0]);
        }
    });
    
    fileInput.addEventListener('change', () => {
        if (fileInput.files.length) {
            handleFileUpload(fileInput.files[0]);
        }
    });
}

// File Upload & Classification
function handleFileUpload(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    const progressContainer = document.getElementById('upload-progress-container');
    const progressBar = document.getElementById('upload-progress');
    const progressStatus = document.getElementById('progress-status');
    const resultsEmpty = document.getElementById('results-empty-state');
    const resultsActive = document.getElementById('results-active-state');
    
    // Show Progress
    progressContainer.classList.remove('hidden');
    progressBar.style.width = '20%';
    progressStatus.textContent = 'Uploading file...';
    
    // Reset Results UI
    resultsActive.classList.add('hidden');
    resultsEmpty.classList.remove('hidden');
    resultsEmpty.innerHTML = `
        <div class="btn-loader"></div>
        <h3>Analyzing Document</h3>
        <p>Parsing structures, performing OCR text extraction, and running inference model...</p>
    `;
    
    progressBar.style.width = '60%';
    progressStatus.textContent = 'Extracting text & running OCR...';
    
    fetch('/api/classify', {
        method: 'POST',
        body: formData
    })
    .then(async (response) => {
        progressBar.style.width = '100%';
        if (!response.ok) {
            const errData = await response.json();
            throw new Error(errData.detail || 'Classification failed.');
        }
        return response.json();
    })
    .then((data) => {
        progressContainer.classList.add('hidden');
        displayClassificationResult(data);
    })
    .catch((err) => {
        progressContainer.classList.add('hidden');
        
        // Show detailed error state
        resultsEmpty.innerHTML = `
            <svg style="color: var(--color-danger)" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
            <h3>Analysis Failed</h3>
            <p style="color: var(--color-danger); max-width: 400px; white-space: pre-wrap;">${err.message}</p>
            <button class="btn btn-primary" onclick="resetUploadUI()" style="margin-top:10px; padding: 6px 12px; font-size:11px;">Reset</button>
        `;
    });
}

function resetUploadUI() {
    const resultsEmpty = document.getElementById('results-empty-state');
    resultsEmpty.innerHTML = `
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/></svg>
        <h3>Awaiting Analysis</h3>
        <p>Once you upload a document, its classification, confidence score, and explainability analytics will appear here.</p>
    `;
    document.getElementById('file-input').value = '';
}

// Display Prediction Details
function displayClassificationResult(data) {
    const resultsEmpty = document.getElementById('results-empty-state');
    const resultsActive = document.getElementById('results-active-state');
    
    resultsEmpty.classList.add('hidden');
    resultsActive.classList.remove('hidden');
    
    // Update texts
    document.getElementById('result-class').textContent = data.prediction;
    document.getElementById('result-filename').textContent = data.filename;
    document.getElementById('extracted-raw-text').textContent = data.extracted_text;
    
    // Confidence Circular Gauge calculation
    const percentage = Math.round(data.confidence * 100);
    document.getElementById('confidence-percentage').textContent = `${percentage}%`;
    
    // Circumference of radius 40 circle is 2 * pi * 40 = 251.2
    const ring = document.getElementById('confidence-ring');
    const offset = 251.2 - (percentage / 100) * 251.2;
    ring.style.strokeDashoffset = offset;
    
    // Color gauge based on confidence level
    if (percentage > 80) {
        ring.style.stroke = 'var(--color-success)';
    } else if (percentage > 50) {
        ring.style.stroke = 'var(--color-warning)';
    } else {
        ring.style.stroke = 'var(--color-danger)';
    }
    
    // Render keywords pills
    const keywordsContainer = document.getElementById('explanation-keywords-container');
    keywordsContainer.innerHTML = '';
    
    const keyData = data.explanations;
    if (keyData.keywords && keyData.keywords.length) {
        keyData.keywords.forEach(word => {
            const pill = document.createElement('span');
            pill.className = 'keyword-pill';
            pill.textContent = word;
            keywordsContainer.appendChild(pill);
        });
    } else {
        keywordsContainer.innerHTML = '<span class="text-muted" style="font-size:12px;">No keywords identified.</span>';
    }
    
    // Render explanation list
    const explanationList = document.getElementById('explanation-list');
    explanationList.innerHTML = '';
    if (keyData.details && keyData.details.length) {
        keyData.details.forEach(detail => {
            const p = document.createElement('p');
            p.textContent = detail;
            explanationList.appendChild(p);
        });
    } else {
        explanationList.innerHTML = '<p class="text-muted">No coefficient details available.</p>';
    }
    
    // Render highlights
    const highlightsContainer = document.getElementById('explanation-highlights');
    highlightsContainer.innerHTML = '';
    if (keyData.highlights && keyData.highlights.length) {
        keyData.highlights.forEach(hl => {
            const div = document.createElement('div');
            div.className = 'highlight-item';
            div.innerHTML = `
                <div class="highlight-keyword">Keyword: ${hl.keyword}</div>
                <div class="highlight-snippet">${hl.snippet}</div>
            `;
            highlightsContainer.appendChild(div);
        });
    } else {
        highlightsContainer.innerHTML = '<p class="text-muted" style="font-size:12px; font-style:italic;">No section snips available.</p>';
    }
    
    // Reset tab to explanation view
    switchResultTab('explanation');
}

// Fetch Metrics API
function loadMetrics() {
    fetch('/api/metrics')
    .then(res => res.json())
    .then(data => {
        // Global metric text
        document.getElementById('val-accuracy').textContent = `${(data.accuracy * 100).toFixed(1)}%`;
        document.getElementById('val-precision').textContent = `${(data.macro_precision * 100).toFixed(1)}%`;
        document.getElementById('val-recall').textContent = `${(data.macro_recall * 100).toFixed(1)}%`;
        document.getElementById('val-f1').textContent = `${(data.macro_f1_score * 100).toFixed(1)}%`;
        
        // Render Class metrics table
        const tbody = document.getElementById('class-metrics-tbody');
        tbody.innerHTML = '';
        
        for (const [cls, m] of Object.entries(data.class_metrics)) {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td><strong>${cls}</strong></td>
                <td>${(m.precision * 100).toFixed(1)}%</td>
                <td>${(m.recall * 100).toFixed(1)}%</td>
                <td>${(m.f1_score * 100).toFixed(1)}%</td>
                <td>${m.support}</td>
            `;
            tbody.appendChild(tr);
        }
        
        // Render Confusion Matrix
        renderConfusionMatrix(data.confusion_matrix, Object.keys(data.class_metrics));
    })
    .catch(err => {
        console.error('Error fetching metrics:', err);
    });
}

// Draw Confusion Matrix
function renderConfusionMatrix(matrix, classes) {
    const grid = document.getElementById('confusion-matrix-grid');
    grid.innerHTML = '';
    
    // 1. Column header row (Top Left blank + 8 columns headers)
    const blank = document.createElement('div');
    blank.className = 'cm-cell cm-header-cell';
    blank.textContent = 'Act \\ Pred';
    grid.appendChild(blank);
    
    classes.forEach(cls => {
        const cell = document.createElement('div');
        cell.className = 'cm-cell cm-header-cell';
        cell.textContent = cls.substring(0, 5) + '.'; // Abbreviate
        cell.title = cls;
        grid.appendChild(cell);
    });
    
    // 2. Rows: Label + Values
    classes.forEach((rowClass, rIdx) => {
        // Row label
        const rLabel = document.createElement('div');
        rLabel.className = 'cm-cell cm-row-label';
        rLabel.textContent = rowClass.substring(0, 5) + '.';
        rLabel.title = rowClass;
        grid.appendChild(rLabel);
        
        // Row sum for intensity calculation
        const rowSum = matrix[rIdx].reduce((a, b) => a + b, 0) || 1;
        
        // Cells
        classes.forEach((colClass, cIdx) => {
            const val = matrix[rIdx][cIdx];
            const cell = document.createElement('div');
            cell.className = 'cm-cell cm-value-cell';
            cell.textContent = val;
            cell.title = `Actual: ${rowClass}, Predicted: ${colClass} (Count: ${val})`;
            
            if (rIdx === cIdx) {
                cell.classList.add('diagonal');
                // Intensity level
                const ratio = val / rowSum;
                if (ratio > 0.7) {
                    cell.classList.add('high-intensity');
                } else if (ratio > 0.3) {
                    cell.classList.add('medium-intensity');
                }
            } else if (val > 0) {
                cell.classList.add('error-cell');
                if (val > 2) {
                    cell.classList.add('high-error');
                }
            }
            
            grid.appendChild(cell);
        });
    });
}

// Retrain Classifier Action
function retrainModel() {
    const btn = document.getElementById('btn-retrain');
    const loader = document.getElementById('retrain-loader');
    
    btn.disabled = true;
    loader.classList.remove('hidden');
    
    fetch('/api/train', {
        method: 'POST'
    })
    .then(res => res.json())
    .then(data => {
        btn.disabled = false;
        loader.classList.add('hidden');
        loadMetrics();
        loadDataset(); // Count might have changed if custom examples added
    })
    .catch(err => {
        btn.disabled = false;
        loader.classList.add('hidden');
        alert('Model retraining failed: ' + err.message);
    });
}

// Fetch Dataset Explorer
function loadDataset() {
    fetch('/api/dataset')
    .then(res => res.json())
    .then(data => {
        datasetData = data;
        
        // Total description
        document.getElementById('dataset-total-desc').textContent = `Total training examples: ${data.total_count}`;
        
        // Render Class Tabs inside Dataset Explorer
        const tabsContainer = document.getElementById('dataset-class-tabs');
        tabsContainer.innerHTML = '';
        
        data.classes.forEach(cls => {
            const count = data.grouped_data[cls].length;
            const tabBtn = document.createElement('button');
            tabBtn.className = `dataset-class-tab ${cls === activeDatasetClass ? 'active' : ''}`;
            tabBtn.textContent = `${cls} (${count})`;
            tabBtn.onclick = () => selectDatasetClass(cls);
            tabsContainer.appendChild(tabBtn);
        });
        
        // Display active class list
        renderDatasetSnippets();
    })
    .catch(err => {
        console.error('Error fetching dataset:', err);
    });
}

function selectDatasetClass(cls) {
    activeDatasetClass = cls;
    
    // Update active tab buttons
    document.querySelectorAll('.dataset-class-tab').forEach(tab => {
        tab.classList.remove('active');
        if (tab.textContent.startsWith(cls)) {
            tab.classList.add('active');
        }
    });
    
    renderDatasetSnippets();
}

function renderDatasetSnippets() {
    if (!datasetData) return;
    
    const countSpan = document.getElementById('dataset-class-count');
    const listContainer = document.getElementById('dataset-snippets-list');
    listContainer.innerHTML = '';
    
    const items = datasetData.grouped_data[activeDatasetClass];
    countSpan.textContent = items.length;
    
    if (items.length === 0) {
        listContainer.innerHTML = '<div class="text-muted" style="padding:20px; text-align:center; font-size:12px; font-style:italic;">No training examples for this class.</div>';
        return;
    }
    
    items.forEach(item => {
        const card = document.createElement('div');
        card.className = 'snippet-card';
        card.textContent = item.text_snippet;
        card.title = "Click to view full text (logged in console)";
        card.onclick = () => console.log('Full Text:', item.full_text);
        listContainer.appendChild(card);
    });
}

// Add Custom Training Example Form
function addTrainingExample(e) {
    e.preventDefault();
    
    const label = document.getElementById('form-label-select').value;
    const text = document.getElementById('form-text-input').value;
    const btn = document.getElementById('btn-add-example');
    const feedback = document.getElementById('feedback-message');
    
    if (!label || !text.strip()) return;
    
    btn.disabled = true;
    
    fetch('/api/dataset/add', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ text, label })
    })
    .then(res => res.json())
    .then(data => {
        btn.disabled = false;
        
        // Show success notification
        feedback.classList.remove('hidden');
        feedback.textContent = 'Example added to training dataset!';
        setTimeout(() => feedback.classList.add('hidden'), 3000);
        
        // Reset form
        document.getElementById('form-text-input').value = '';
        document.getElementById('form-label-select').value = '';
        
        // Reload dataset info
        loadDataset();
    })
    .catch(err => {
        btn.disabled = false;
        feedback.classList.remove('hidden');
        feedback.style.color = 'var(--color-danger)';
        feedback.style.borderColor = 'rgba(239, 68, 68, 0.2)';
        feedback.style.background = 'rgba(239, 68, 68, 0.1)';
        feedback.textContent = 'Error: ' + err.message;
        setTimeout(() => {
            feedback.classList.add('hidden');
            feedback.style.color = '';
            feedback.style.borderColor = '';
            feedback.style.background = '';
        }, 5000);
    });
}

// Helper to replace standard string strip
String.prototype.strip = function() {
    return this.trim();
};
