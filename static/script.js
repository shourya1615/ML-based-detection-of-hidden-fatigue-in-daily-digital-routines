/* ════════════════════════════════════════════════════════════
   NeuroSync — script.js  (B&W Edition)
   WebSocket, Charts, Gauge, Dataset Modal, Manual/Auto Mode
   ════════════════════════════════════════════════════════════ */
'use strict';

// ─── Chart.js globals ─────────────────────────────────────────────── //
Chart.defaults.color = '#666';
Chart.defaults.font.family = 'Outfit';

const MAX_PTS = 40;
const ts       = [], fScores = [], typingSp = [], backSp = [], mouseVel = [];

const monoLine = (color='rgba(255,255,255,0.85)') => ({ borderColor: color, borderWidth: 2, tension: 0.4, pointRadius: 0 });

function gradFill(ctx, a, b) {
    const g = ctx.createLinearGradient(0, 0, 0, 130);
    g.addColorStop(0, a); g.addColorStop(1, b); return g;
}

const sharedOpts = {
    responsive: true, maintainAspectRatio: false,
    plugins: { legend: { display: false }, tooltip: { mode: 'index', intersect: false } },
    scales: {
        x: { grid: { color: 'rgba(255,255,255,0.04)' }, ticks: { maxTicksLimit: 6, font: { size: 10 }, color: '#555' } },
        y: { grid: { color: 'rgba(255,255,255,0.04)' }, ticks: { font: { size: 10 }, color: '#555' } }
    },
    animation: { duration: 450, easing: 'easeOutCubic' }
};

// 1. Fatigue Trend
const ctxF = document.getElementById('fatigue-chart').getContext('2d');
const fatigueChart = new Chart(ctxF, {
    type: 'line',
    data: { labels: ts, datasets: [{
        label: 'Fatigue %', data: fScores,
        ...monoLine(), fill: true,
        backgroundColor: gradFill(ctxF, 'rgba(255,255,255,0.18)', 'rgba(255,255,255,0.0)'),
    }]},
    options: { ...sharedOpts, scales: { ...sharedOpts.scales, y: { ...sharedOpts.scales.y, min: 0, max: 100 } } }
});

// 2. Keystroke
const ctxK = document.getElementById('keystroke-chart').getContext('2d');
const keystrokeChart = new Chart(ctxK, {
    type: 'line',
    data: { labels: ts, datasets: [
        { label: 'Typing (k/s)', data: typingSp, ...monoLine('rgba(255,255,255,0.85)') },
        { label: 'Backspace %', data: backSp,   ...monoLine('rgba(255,255,255,0.35)'), borderDash: [4,3] }
    ]},
    options: { ...sharedOpts, plugins: { legend: { display: true, labels: { font: { size: 10 }, boxWidth: 12, color: '#666' } } } }
});

// 3. Mouse Velocity
const ctxM = document.getElementById('mouse-chart').getContext('2d');
const mouseChart = new Chart(ctxM, {
    type: 'line',
    data: { labels: ts, datasets: [{
        label: 'Velocity', data: mouseVel,
        ...monoLine('rgba(255,255,255,0.75)'), fill: true,
        backgroundColor: gradFill(ctxM, 'rgba(255,255,255,0.12)', 'rgba(255,255,255,0.0)'),
    }]},
    options: { ...sharedOpts }
});

// ─── Push data helper ──────────────────────────────────────────────── //
function pushData(timeLabel, score, payload) {
    if (ts.length >= MAX_PTS) { ts.shift(); fScores.shift(); typingSp.shift(); backSp.shift(); mouseVel.shift(); }
    ts.push(timeLabel);
    fScores.push(+(score * 100).toFixed(1));
    typingSp.push(+(payload.typing_speed || 0).toFixed(2));
    backSp.push(+((payload.backspace_rate || 0) * 100).toFixed(1));
    mouseVel.push(+(payload.avg_velocity || 0).toFixed(1));
    fatigueChart.update('none');
    keystrokeChart.update('none');
    mouseChart.update('none');
}

// ─── Gauge ─────────────────────────────────────────────────────────── //
const gaugeArc   = document.getElementById('gauge-arc');
const gaugeScore = document.getElementById('gauge-score');
const gaugeLevel = document.getElementById('gauge-level');
const gaugeCard  = document.getElementById('gauge-card');
const ARC_LEN    = 251.2;

function setGauge(scoreNorm, label) {
    gaugeArc.style.strokeDashoffset = ARC_LEN * (1 - scoreNorm);
    gaugeScore.textContent = (scoreNorm * 100).toFixed(0) + '%';
    gaugeLevel.textContent = label;
    gaugeCard.className = 'card gauge-card';
    const lc = label.toLowerCase();
    if (lc === 'high')      gaugeCard.classList.add('state-high');
    else if (lc === 'mild') gaugeCard.classList.add('state-mild');
    else                    gaugeCard.classList.add('state-normal');
}

// ─── Alert ─────────────────────────────────────────────────────────── //
const alertBanner = document.getElementById('alert-banner');
const alertTitle  = document.getElementById('alert-title');
const alertDesc   = document.getElementById('alert-desc');
const alertIcon   = document.getElementById('alert-icon');

function setAlert(label, explanation) {
    alertBanner.style.display = 'flex';
    alertBanner.className = 'alert-banner';
    if (label === 'High')      { alertBanner.classList.add('danger'); alertIcon.textContent = '🚨'; alertTitle.textContent = 'CRITICAL FATIGUE'; }
    else if (label === 'Mild') { alertBanner.classList.add('warn');   alertIcon.textContent = '⚠';  alertTitle.textContent = 'ELEVATED FATIGUE'; }
    else                       { alertBanner.classList.add('good');   alertIcon.textContent = '✓';  alertTitle.textContent = 'STABLE STATE'; }
    alertDesc.textContent = explanation || '';
}

// ─── Metrics ───────────────────────────────────────────────────────── //
function updateMetrics(p) {
    document.getElementById('m-typing').textContent    = (p.typing_speed    || 0).toFixed(2);
    document.getElementById('m-backspace').textContent = ((p.backspace_rate  || 0) * 100).toFixed(1) + '%';
    document.getElementById('m-velocity').textContent  = Math.round(p.avg_velocity || 0);
    document.getElementById('m-idle').textContent      = ((p.idle_ratio      || 0) * 100).toFixed(0) + '%';
    document.getElementById('m-clicks').textContent    = (p.click_frequency  || 0).toFixed(3);
    document.getElementById('m-pauses').textContent    = `${p.pause_count || 0} pause(s)`;
    const sec = Math.floor(p.elapsed_sec || 0);
    document.getElementById('m-elapsed').textContent   =
        `${Math.floor(sec/60).toString().padStart(2,'0')}:${(sec%60).toString().padStart(2,'0')}`;
}

// ─── Explainability ────────────────────────────────────────────────── //
function renderExplanation(result) {
    if (!result?.explanation) return;
    document.getElementById('explain-sentence').textContent = result.explanation;
    const factorsEl = document.getElementById('explain-factors');
    factorsEl.innerHTML = '';
    (result.contributing_factors || []).forEach(f => {
        const tag = document.createElement('span');
        tag.className = 'explain-tag'; tag.textContent = f;
        factorsEl.appendChild(tag);
    });
    const barsEl = document.getElementById('feature-bars');
    barsEl.innerHTML = '';
    const feats = result.top_features || {};
    const maxVal = Math.max(...Object.values(feats), 0.001);
    Object.entries(feats).slice(0,5).forEach(([name, val]) => {
        const pct = ((val / maxVal) * 100).toFixed(0);
        barsEl.innerHTML += `
        <div class="feat-row">
            <div class="feat-name" title="${name}">${name}</div>
            <div class="feat-bar-bg"><div class="feat-bar-fill" style="width:${pct}%"></div></div>
            <div class="feat-pct">${(val*100).toFixed(1)}%</div>
        </div>`;
    });
}

// ─── Session History ───────────────────────────────────────────────── //
const historyBody = document.getElementById('history-body');

async function loadHistory() {
    try {
        const data = await (await fetch('/api/sessions')).json();
        const sessions = data.sessions;
        if (!sessions?.length) {
            historyBody.innerHTML = '<tr><td colspan="5" class="empty-row">No sessions yet</td></tr>';
            return;
        }
        historyBody.innerHTML = sessions.slice().reverse().slice(0, 20).map(s => {
            const badge = { Normal:'badge-normal', Mild:'badge-mild', High:'badge-high' }[s.fatigue_label] || 'badge-normal';
            const t = (s.timestamp||'—').replace('T',' ').replace('Z','');
            const dur = s.session_duration ? `${Math.round(+s.session_duration/60)}m` : '—';
            const mode = +s.fatigue_score_raw >= 1 ? 'Manual' : 'Auto';
            return `<tr>
                <td>${t}</td><td>${dur}</td><td>${s.activity_label||'—'}</td>
                <td style="color:var(--text-faint)">${mode}</td>
                <td><span class="badge ${badge}">${s.fatigue_label}</span></td>
            </tr>`;
        }).join('');
    } catch(e) {}
}

// ─── Model Status ──────────────────────────────────────────────────── //
const modelChip = document.getElementById('model-chip');
async function checkModelStatus() {
    try {
        const d = await (await fetch('/api/model/status')).json();
        if (d.model_loaded) {
            modelChip.textContent = `⬤ Model Ready · ${d.training_rows} rows`;
            modelChip.classList.add('ready');
        }
    } catch(e) {}
}

// ═══════════════════════════════════════════════════════════════════════
// DATASET MODAL
// ═══════════════════════════════════════════════════════════════════════
const datasetModal  = document.getElementById('dataset-modal');
const datasetMeta   = document.getElementById('dataset-meta');
const datasetThead  = document.getElementById('dataset-thead');
const datasetTbody  = document.getElementById('dataset-tbody');
const datasetTotal  = document.getElementById('dataset-total');
const pageInfo      = document.getElementById('page-info');
const pagePrev      = document.getElementById('page-prev');
const pageNext      = document.getElementById('page-next');

// Columns to highlight prominently
const KEY_COLS = ['fatigue_label', 'typing_speed', 'backspace_rate', 'idle_ratio', 'session_duration', 'activity_label', 'timestamp'];

let dsPage = 1;
const DS_PAGE_SIZE = 50;
let dsTotalPages = 1;

async function loadDataset(page = 1) {
    datasetTbody.innerHTML = '<tr><td colspan="10" class="empty-row">Loading…</td></tr>';
    try {
        const data = await (await fetch(`/api/dataset?page=${page}&page_size=${DS_PAGE_SIZE}`)).json();
        const { total, columns, rows } = data;
        dsTotalPages = Math.max(1, Math.ceil(total / DS_PAGE_SIZE));
        dsPage = page;

        // Meta bar
        datasetMeta.innerHTML = `<span>Total rows: <strong>${total}</strong></span>
            <span>Columns: <strong>${(columns||[]).length}</strong></span>
            <span>Page: <strong>${page} / ${dsTotalPages}</strong></span>`;

        datasetTotal.textContent = `${total} rows`;
        pageInfo.textContent = `Page ${page} / ${dsTotalPages}`;
        pagePrev.disabled = page <= 1;
        pageNext.disabled = page >= dsTotalPages;

        // Build header — only show key cols first then rest
        if (!columns?.length) {
            datasetThead.innerHTML = '';
            datasetTbody.innerHTML = '<tr><td colspan="10" class="empty-row">Dataset is empty</td></tr>';
            return;
        }

        const orderedCols = [...KEY_COLS.filter(c => columns.includes(c)), ...columns.filter(c => !KEY_COLS.includes(c))];
        datasetThead.innerHTML = '<tr>' + orderedCols.map(c =>
            `<th${KEY_COLS.includes(c) ? ' style="color:rgba(255,255,255,0.6)"' : ''}>${c}</th>`
        ).join('') + '</tr>';

        if (!rows?.length) {
            datasetTbody.innerHTML = '<tr><td colspan="' + orderedCols.length + '" class="empty-row">No rows on this page</td></tr>';
            return;
        }

        datasetTbody.innerHTML = rows.map(row => `<tr>` +
            orderedCols.map(col => {
                const val = row[col] ?? '';
                const isKey = KEY_COLS.includes(col);
                let cellClass = isKey ? ' class="col-highlight"' : '';
                // Color fatigue_label badge inline
                if (col === 'fatigue_label') {
                    const bClass = { Normal:'badge-normal', Mild:'badge-mild', High:'badge-high' }[val] || 'badge-normal';
                    return `<td><span class="badge ${bClass}">${val}</span></td>`;
                }
                // Truncate long timestamps
                const display = (typeof val === 'string' && val.length > 20) ? val.slice(0, 20) : val;
                return `<td${cellClass}>${display}</td>`;
            }).join('') + `</tr>`
        ).join('');

    } catch(e) {
        datasetTbody.innerHTML = `<tr><td colspan="10" class="empty-row">Error loading dataset: ${e.message}</td></tr>`;
    }
}

document.getElementById('btn-view-dataset').addEventListener('click', () => {
    datasetModal.classList.remove('hidden');
    loadDataset(1);
});
document.getElementById('modal-close-btn').addEventListener('click', () => {
    datasetModal.classList.add('hidden');
});
datasetModal.addEventListener('click', (e) => {
    if (e.target === datasetModal) datasetModal.classList.add('hidden');
});
pagePrev.addEventListener('click', () => { if (dsPage > 1) loadDataset(dsPage - 1); });
pageNext.addEventListener('click', () => { if (dsPage < dsTotalPages) loadDataset(dsPage + 1); });

// ═══════════════════════════════════════════════════════════════════════
// MANUAL / AUTO MODE TOGGLE
// ═══════════════════════════════════════════════════════════════════════
let detectionMode = 'auto'; // 'auto' | 'manual'
let lastAutoResult = null;  // store model result for auto-save

const modeAutoBtn   = document.getElementById('mode-auto-btn');
const modeManualBtn = document.getElementById('mode-manual-btn');

function setMode(mode) {
    detectionMode = mode;
    modeAutoBtn.classList.toggle('active', mode === 'auto');
    modeManualBtn.classList.toggle('active', mode === 'manual');
    // If switching modes, hide both post-stop sections
    document.getElementById('label-section').style.display = 'none';
    document.getElementById('auto-save-section').style.display = 'none';
    document.getElementById('auto-result-box').style.display = 'none';
}

modeAutoBtn.addEventListener('click', () => setMode('auto'));
modeManualBtn.addEventListener('click', () => setMode('manual'));

// ═══════════════════════════════════════════════════════════════════════
// SESSION CONTROLS
// ═══════════════════════════════════════════════════════════════════════
let sessionRunning = false;
let sessionId = null;

const btnStart    = document.getElementById('btn-start');
const btnStop     = document.getElementById('btn-stop');
const btnLabel    = document.getElementById('btn-label');
const btnAutoSave = document.getElementById('btn-auto-save');
const scoreInput  = document.getElementById('fatigue-score-input');
const scoreDisp   = document.getElementById('score-display');
const actSel      = document.getElementById('activity-select');
const actSelAuto  = document.getElementById('activity-select-auto');
const sessionElap = document.getElementById('session-elapsed');
const sessionIdDp = document.getElementById('session-id-display');
const statusDot   = document.getElementById('status-dot');
const statusText  = document.getElementById('status-text');

scoreInput.addEventListener('input', () => { scoreDisp.textContent = scoreInput.value; });

btnStart.addEventListener('click', async () => {
    try {
        const d = await (await fetch('/api/session/start', { method: 'POST' })).json();
        sessionId = d.session_id;
        sessionRunning = true;
        btnStart.disabled = true;
        btnStop.disabled = false;
        document.getElementById('label-section').style.display = 'none';
        document.getElementById('auto-save-section').style.display = 'none';
        document.getElementById('auto-result-box').style.display = 'none';
        sessionElap.textContent = 'Recording…';
        sessionIdDp.textContent = `ID: ${sessionId}`;
        statusDot.className = 'status-dot recording';
        statusText.textContent = 'Recording Behavior';
    } catch(e) { alert('Failed to start session: ' + e.message); }
});

btnStop.addEventListener('click', async () => {
    try {
        await fetch('/api/session/stop', { method: 'POST' });
        sessionRunning = false;
        btnStart.disabled = false;
        btnStop.disabled = true;
        sessionElap.textContent = 'Session stopped';
        statusDot.className = 'status-dot live';
        statusText.textContent = 'Analysis Ready';

        // Always fetch model prediction
        const pred = await (await fetch('/api/session/predict')).json();
        lastAutoResult = pred;

        if (pred.label) {
            setGauge(pred.score, pred.label);
            setAlert(pred.label, pred.explanation);
            renderExplanation(pred);
        }

        if (detectionMode === 'auto') {
            // Show auto-detected result and activity tag for saving
            const box = document.getElementById('auto-result-box');
            document.getElementById('auto-detect-label').textContent = pred.label || '—';
            document.getElementById('auto-detect-score').textContent =
                pred.label ? `Score: ${(pred.score * 100).toFixed(0)}% · ${pred.explanation ? pred.explanation.slice(0, 60) + '…' : ''}` : '';
            box.style.display = 'block';
            document.getElementById('auto-save-section').style.display = 'block';
        } else {
            // Show manual label slider
            document.getElementById('label-section').style.display = 'block';
        }
    } catch(e) { alert('Failed to stop session: ' + e.message); }
});

// Manual: user labels + saves
btnLabel.addEventListener('click', async () => {
    try {
        await fetch('/api/session/label', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ fatigue_score: parseInt(scoreInput.value), activity_label: actSel.value })
        });
        document.getElementById('label-section').style.display = 'none';
        sessionElap.textContent = 'Session saved ✓';
        await loadHistory();
        await checkModelStatus();
    } catch(e) { alert('Failed to save label: ' + e.message); }
});

// Auto: save with model's label (fatigue_score = 0 signals auto-mode to server)
btnAutoSave.addEventListener('click', async () => {
    if (!lastAutoResult) return;
    // Map predicted label back to a score for storage
    const labelToScore = { Normal: 1, Mild: 3, High: 5 };
    const autoScore = labelToScore[lastAutoResult.label] ?? 3;
    try {
        await fetch('/api/session/label', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ fatigue_score: autoScore, activity_label: actSelAuto.value })
        });
        document.getElementById('auto-save-section').style.display = 'none';
        document.getElementById('auto-result-box').style.display = 'none';
        sessionElap.textContent = 'Session saved ✓ (Auto)';
        await loadHistory();
        await checkModelStatus();
    } catch(e) { alert('Failed to save auto-labeled session: ' + e.message); }
});

// ═══════════════════════════════════════════════════════════════════════
// WEBSOCKET LIVE STREAM
// ═══════════════════════════════════════════════════════════════════════
let ws;
function connectWS() {
    ws = new WebSocket(`ws://${location.host}/ws/live`);
    ws.onopen = () => { statusDot.className = 'status-dot live'; statusText.textContent = 'Connected'; };
    ws.onmessage = (ev) => {
        const data = JSON.parse(ev.data);
        if (!data.session_active) return;
        const result = data.result || {};
        const score  = result.score || 0;
        const label  = result.label || '—';
        const now    = new Date().toLocaleTimeString([], { hour:'2-digit', minute:'2-digit', second:'2-digit' });
        pushData(now, score, data);
        updateMetrics(data);
        if (result.label) {
            setGauge(score, label);
            renderExplanation(result);
            if (sessionRunning) setAlert(label, result.explanation);
        }
    };
    ws.onclose = () => {
        statusDot.className = 'status-dot'; statusText.textContent = 'Reconnecting…';
        setTimeout(connectWS, 3000);
    };
    ws.onerror = () => ws.close();
}

// ─── Boot ──────────────────────────────────────────────────────────── //
(async function init() {
    await checkModelStatus();
    await loadHistory();
    connectWS();
    setInterval(loadHistory, 30_000);
})();
