// ===== Toast Notification System =====
class ToastNotification {
    constructor() {
        this.container = this.createContainer();
    }

    createContainer() {
        let container = document.getElementById('toast-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'toast-container';
            container.className = 'toast-container';
            document.body.appendChild(container);
        }
        return container;
    }

    show(message, type = 'info', duration = 3000) {
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        
        const icon = {
            'success': '✓',
            'error': '✕',
            'warning': '⚠',
            'info': 'ℹ',
            'loading': '⏳'
        }[type] || 'ℹ';

        toast.innerHTML = `
            <span class="toast-icon">${icon}</span>
            <span class="toast-message">${message}</span>
        `;

        this.container.appendChild(toast);
        setTimeout(() => toast.classList.add('show'), 10);

        if (duration > 0) {
            setTimeout(() => {
                toast.classList.remove('show');
                setTimeout(() => toast.remove(), 300);
            }, duration);
        }

        return toast;
    }

    success(message, duration = 3000) { return this.show(message, 'success', duration); }
    error(message, duration = 4000) { return this.show(message, 'error', duration); }
    warning(message, duration = 3500) { return this.show(message, 'warning', duration); }
    info(message, duration = 3000) { return this.show(message, 'info', duration); }
    loading(message) { return this.show(message, 'loading', 0); }

    remove(toast) {
        if (toast) {
            toast.classList.remove('show');
            setTimeout(() => toast.remove(), 300);
        }
    }
}

const toast = new ToastNotification();

// ===== Modal System =====
class Modal {
    constructor() {
        this.overlay = this.createOverlay();
    }

    createOverlay() {
        let overlay = document.getElementById('modal-overlay');
        if (!overlay) {
            overlay = document.createElement('div');
            overlay.id = 'modal-overlay';
            overlay.className = 'modal-overlay';
            document.body.appendChild(overlay);
        }
        return overlay;
    }

    show(title, content, buttons = []) {
        const modal = document.createElement('div');
        modal.className = 'modal';
        
        let buttonsHtml = '';
        if (buttons.length > 0) {
            buttonsHtml = '<div class="modal-buttons">';
            buttons.forEach(btn => {
                buttonsHtml += `<button class="btn ${btn.class || 'primary'}" data-action="${btn.action}">${btn.text}</button>`;
            });
            buttonsHtml += '</div>';
        }

        modal.innerHTML = `
            <div class="modal-header">
                <h3>${title}</h3>
                <button class="modal-close" aria-label="Close">✕</button>
            </div>
            <div class="modal-content">${content}</div>
            ${buttonsHtml}
        `;

        this.overlay.innerHTML = '';
        this.overlay.appendChild(modal);
        this.overlay.classList.add('show');

        return new Promise((resolve) => {
            modal.querySelector('.modal-close').addEventListener('click', () => {
                this.hide();
                resolve(null);
            });

            this.overlay.addEventListener('click', (e) => {
                if (e.target === this.overlay) {
                    this.hide();
                    resolve(null);
                }
            });

            modal.querySelectorAll('[data-action]').forEach(btn => {
                btn.addEventListener('click', () => {
                    const action = btn.getAttribute('data-action');
                    this.hide();
                    resolve(action);
                });
            });
        });
    }

    confirm(title, message) {
        return this.show(title, `<p>${message}</p>`, [
            { text: 'Cancel', class: 'primary', action: 'cancel' },
            { text: 'Confirm', class: 'success', action: 'confirm' }
        ]);
    }

    hide() {
        this.overlay.classList.remove('show');
        setTimeout(() => { this.overlay.innerHTML = ''; }, 300);
    }
}

const modal = new Modal();

// ===== Navigation =====
document.querySelectorAll('.nav-item').forEach(item => {
    item.addEventListener('click', (e) => {
        e.preventDefault();
        const page = item.dataset.page;
        
        document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
        item.classList.add('active');
        
        document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
        document.getElementById(page).classList.add('active');
    });
});

// ===== Candidate Management =====
let candidateCount = 0;
let inMemoryCandidates = [];
let isInitialLoad = true;

function addCandidate(name = '', profile = '') {
    candidateCount++;
    const container = document.getElementById('candidates-list');
    const div = document.createElement('div');
    div.className = 'candidate-item';
    div.setAttribute('data-cand-id', candidateCount);
    div.innerHTML = `
        <div class="candidate-header">
            <input type="text" placeholder="Candidate Name" id="cand-name-${candidateCount}" value="${name}">
            <button class="btn danger" onclick="removeCandidate(this)">✕</button>
        </div>
        <textarea placeholder="Candidate profile, qualifications, experience, education..." id="cand-profile-${candidateCount}">${profile}</textarea>
    `;
    container.appendChild(div);
    syncToMemory();
}

function removeCandidate(btn) {
    btn.closest('.candidate-item').remove();
    syncToMemory();
    if (!isInitialLoad) {
        toast.info('Candidate removed (click Save to persist)');
    }
}

function syncToMemory() {
    inMemoryCandidates = [];
    document.querySelectorAll('.candidate-item').forEach(item => {
        const name = item.querySelector('input').value.trim();
        const profile = item.querySelector('textarea').value.trim();
        if (name && profile) {
            inMemoryCandidates.push({ name, profile });
        }
    });
}

async function saveCandidates() {
    try {
        syncToMemory();
        
        if (inMemoryCandidates.length === 0) {
            toast.warning('No candidates to save');
            return;
        }

        const loadingToast = toast.loading('Saving candidates...');

        // Clear and add all candidates
        await window.pywebview.api.clear_candidates();
        
        for (const candidate of inMemoryCandidates) {
            const result = await window.pywebview.api.add_candidate(candidate.name, candidate.profile);
            if (!result.success) {
                console.error('Error adding candidate:', result.error);
            }
        }
        
        // Save to CSV
        const saveResult = await window.pywebview.api.save_candidates();
        
        toast.remove(loadingToast);
        
        if (saveResult.success) {
            toast.success(`Successfully saved ${inMemoryCandidates.length} candidate(s)`);
        } else {
            toast.error('Error saving: ' + (saveResult.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Error in saveCandidates:', error);
        toast.error('Error saving candidates: ' + error.message);
    }
}

async function loadCandidatesFromCSV() {
    try {
        const loadingToast = toast.loading('Loading candidates from CSV...');
        
        const loadResult = await window.pywebview.api.load_from_csv();
        
        if (!loadResult.success) {
            throw new Error(loadResult.error || 'Failed to load');
        }
        
        const candidates = await window.pywebview.api.get_candidates();
        
        document.getElementById('candidates-list').innerHTML = '';
        candidateCount = 0;
        inMemoryCandidates = [];
        
        toast.remove(loadingToast);
        
        if (candidates.length === 0) {
            toast.info('No saved candidates found. Loading sample data.');
            loadSampleData();
        } else {
            candidates.forEach(c => {
                addCandidate(c.name, c.profile);
            });
            toast.success(`Loaded ${candidates.length} candidate(s) from CSV`);
        }
        
        isInitialLoad = false;
    } catch (error) {
        console.error('Error loading candidates:', error);
        toast.error('Error loading from CSV: ' + error.message);
        loadSampleData();
        isInitialLoad = false;
    }
}

function loadSampleData() {
    const samples = [
        {
            name: "Jane Doe",
            profile: "Chef with experience in cooking, preparing dishes. Graduate of culinary arts with 3 years experience in restaurant kitchens"
        },
        {
            name: "Bob Smith", 
            profile: "Civil engineer with bachelor of science in civil engineering, math, and calculations. Experience in buildings measurement and structural design"
        },
        {
            name: "Alice Gwayne",
            profile: "Nurse with experience in healthcare and domestic care. Graduate of BS Nursing with 5 years clinical experience"
        }
    ];
    
    document.getElementById('candidates-list').innerHTML = '';
    candidateCount = 0;
    inMemoryCandidates = [];
    
    samples.forEach(s => {
        addCandidate(s.name, s.profile);
    });
    
    document.getElementById('job-desc').value = 
        "Need a chef with or without experience that can cook and prepare dishes for customer with experience in cooking and culinary skills and related with graduated bachelor of science in hospitality management course or culinary courses or vocational courses. Willing to work onsite";
    
    if (!isInitialLoad) {
        toast.info('Sample data loaded');
    }
    
    isInitialLoad = false;
}

async function clearAllCandidates() {
    const result = await modal.confirm(
        'Clear All Candidates',
        'Are you sure you want to clear all candidates? This will remove them from CSV storage and the UI.'
    );

    if (result === 'confirm') {
        try {
            const loadingToast = toast.loading('Clearing candidates...');
            
            await window.pywebview.api.clear_candidates();
            await window.pywebview.api.save_candidates();
            
            document.getElementById('candidates-list').innerHTML = '';
            candidateCount = 0;
            inMemoryCandidates = [];
            
            toast.remove(loadingToast);
            toast.success('All candidates cleared');
        } catch (error) {
            console.error('Error clearing candidates:', error);
            toast.error('Error clearing candidates: ' + error.message);
        }
    }
}

async function analyzeJob() {
    const jobDesc = document.getElementById('job-desc').value.trim();
    if (!jobDesc) {
        toast.warning('Please enter a job description');
        return;
    }
    
    syncToMemory();
    let candidates = [...inMemoryCandidates];
    
    if (candidates.length === 0) {
        try {
            await window.pywebview.api.load_from_csv();
            const csvCandidates = await window.pywebview.api.get_candidates();
            
            if (csvCandidates.length > 0) {
                csvCandidates.forEach(c => candidates.push({ name: c.name, profile: c.profile }));
            }
        } catch (error) {
            console.error('Error loading candidates:', error);
        }
    }
    
    if (candidates.length === 0) {
        toast.warning('Please add candidates or load from CSV');
        return;
    }
    
    const btn = event.target;
    const originalText = btn.innerHTML;
    btn.innerHTML = '<span>⏳</span> Analyzing...';
    btn.disabled = true;
    
    const loadingToast = toast.loading(`Analyzing ${candidates.length} candidate(s)...`);
    
    try {
        const results = await window.pywebview.api.get_recommendations(jobDesc, candidates);
        
        toast.remove(loadingToast);
        displayResults(results);
        
        document.querySelector('[data-page="results"]').click();
        toast.success('Analysis complete!');
    } catch (error) {
        console.error('Error analyzing:', error);
        toast.remove(loadingToast);
        toast.error('Error during analysis: ' + error.message);
    } finally {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
}

function displayResults(results) {
    const container = document.getElementById('results-container');
    const noResults = document.getElementById('no-results');
    
    if (results.length === 0) {
        container.innerHTML = '';
        noResults.style.display = 'block';
        return;
    }
    
    noResults.style.display = 'none';
    
    const getMatchLevel = (score) => {
        if (score >= 0.75) return '<span style="color: #3dd68c; font-weight: 600;">EXCELLENT MATCH</span>';
        if (score >= 0.50) return '<span style="color: #ffd93d; font-weight: 600;">GOOD MATCH</span>';
        return '<span style="color: #ff6b7a; font-weight: 600;">LOW MATCH</span>';
    };
    
    const getQualityStars = (score) => {
        if (score >= 0.75) return '⭐⭐⭐';
        if (score >= 0.50) return '⭐⭐';
        if (score >= 0.30) return '⭐';
        return '❌';
    };
    
    container.innerHTML = results.map((r, i) => `
        <div class="result-card">
            <div class="result-header">
                <div class="result-title">
                    <div class="result-rank">#${i + 1}</div>
                    <h3>${r.name}</h3>
                    <div class="result-quality">${getQualityStars(r.score)} ${getMatchLevel(r.score)}</div>
                </div>
                <div class="result-score">
                    <div class="score-value">${(r.score * 100).toFixed(1)}%</div>
                    <div class="score-label">Match Score</div>
                </div>
            </div>
            
            <div class="result-profile">${r.profile}</div>
            
            <div class="result-breakdown">
                <div class="breakdown-item">
                    <div class="breakdown-label">Semantic</div>
                    <div class="breakdown-value">${(r.semantic * 100).toFixed(0)}%</div>
                </div>
                <div class="breakdown-item">
                    <div class="breakdown-label">Domain Match</div>
                    <div class="breakdown-value">${(r.domain * 100).toFixed(0)}%</div>
                </div>
                <div class="breakdown-item">
                    <div class="breakdown-label">Education</div>
                    <div class="breakdown-value">${(r.education * 100).toFixed(0)}%</div>
                </div>
                <div class="breakdown-item">
                    <div class="breakdown-label">Experience</div>
                    <div class="breakdown-value">${(r.experience * 100).toFixed(0)}%</div>
                </div>
            </div>
        </div>
    `).join('');
}

// Initialize app
async function initializeApp() {
    isInitialLoad = true;
    
    try {
        await window.pywebview.api.init_csv_manager();
        await loadCandidatesFromCSV();
    } catch (error) {
        console.error('Error initializing app:', error);
        loadSampleData();
    }
    
    isInitialLoad = false;
}

// Wait for pywebview API
if (typeof window.pywebview !== 'undefined') {
    setTimeout(initializeApp, 500);
} else {
    setTimeout(() => {
        loadSampleData();
        isInitialLoad = false;
    }, 500);
}