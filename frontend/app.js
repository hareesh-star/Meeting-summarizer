const dropzone = document.getElementById('dropzone');
const audioInput = document.getElementById('audio-input');
const processingCard = document.getElementById('processing-card');
const resultsCard = document.getElementById('results-card');
const historyList = document.getElementById('history-list');

// Drag and drop events
['dragenter', 'dragover'].forEach(eventName => {
  dropzone.addEventListener(eventName, (e) => {
    e.preventDefault();
    dropzone.classList.add('dragover');
  });
});

['dragleave', 'drop'].forEach(eventName => {
  dropzone.addEventListener(eventName, (e) => {
    e.preventDefault();
    dropzone.classList.remove('dragover');
  });
});

dropzone.addEventListener('drop', (e) => {
  const files = e.dataTransfer.files;
  if (files.length > 0) {
    handleFileUpload(files[0]);
  }
});

audioInput.addEventListener('change', (e) => {
  if (e.target.files.length > 0) {
    handleFileUpload(e.target.files[0]);
  }
});

// File upload handler
async function handleFileUpload(file) {
  dropzone.style.display = 'none';
  resultsCard.style.display = 'none';
  processingCard.style.display = 'flex';

  setStepStatus(1);

  const formData = new FormData();
  formData.append('file', file);

  try {
    setTimeout(() => setStepStatus(2), 1200);

    const response = await fetch('/api/upload', {
      method: 'POST',
      body: formData
    });

    setStepStatus(3);

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || 'Failed to process audio file');
    }

    const meetingData = await response.json();
    displayResults(meetingData);
    loadHistory();

  } catch (error) {
    alert('Error: ' + error.message);
    dropzone.style.display = 'flex';
  } finally {
    processingCard.style.display = 'none';
  }
}

function setStepStatus(step) {
  const s1 = document.getElementById('step-1');
  const s2 = document.getElementById('step-2');
  const s3 = document.getElementById('step-3');

  if (s1) s1.className = 'step-pill ' + (step >= 1 ? 'active' : '');
  if (s2) s2.className = 'step-pill ' + (step >= 2 ? 'active' : '');
  if (s3) s3.className = 'step-pill ' + (step >= 3 ? 'active' : '');
}

// Display results
function displayResults(meeting) {
  document.getElementById('res-filename').innerText = meeting.filename;
  document.getElementById('res-date').innerText = new Date(meeting.created_at).toLocaleString();
  document.getElementById('res-summary').innerText = meeting.summary || 'No summary generated.';
  document.getElementById('res-transcript').innerText = meeting.transcript || 'No transcript generated.';

  // Render decisions
  const decisionsEl = document.getElementById('res-decisions');
  decisionsEl.innerHTML = '';
  if (meeting.key_decisions && meeting.key_decisions.length > 0) {
    meeting.key_decisions.forEach(dec => {
      const li = document.createElement('li');
      li.className = 'item-card';
      li.innerHTML = `<span class="bullet"></span> <span>${escapeHtml(dec)}</span>`;
      decisionsEl.appendChild(li);
    });
  } else {
    decisionsEl.innerHTML = '<p style="font-size: 0.85rem; color: var(--text-muted);">No key decisions extracted.</p>';
  }

  // Render action items
  const actionsEl = document.getElementById('res-actions');
  actionsEl.innerHTML = '';
  if (meeting.action_items && meeting.action_items.length > 0) {
    meeting.action_items.forEach(act => {
      const li = document.createElement('li');
      li.className = 'item-card';
      const taskStr = typeof act === 'object' ? act.task || JSON.stringify(act) : act;
      const ownerStr = typeof act === 'object' && act.owner ? act.owner : 'Unassigned';
      const deadlineStr = typeof act === 'object' && act.deadline ? act.deadline : 'Flexible';

      li.innerHTML = `
        <span class="bullet"></span>
        <div style="width: 100%;">
          <div style="font-weight: 500;">${escapeHtml(taskStr)}</div>
          <div style="font-size: 0.75rem; color: var(--text-muted); margin-top: 4px;">
            Assignee: ${escapeHtml(ownerStr)} | Deadline: ${escapeHtml(deadlineStr)}
          </div>
        </div>
      `;
      actionsEl.appendChild(li);
    });
  } else {
    actionsEl.innerHTML = '<p style="font-size: 0.85rem; color: var(--text-muted);">No action items extracted.</p>';
  }

  dropzone.style.display = 'none';
  resultsCard.style.display = 'flex';
  switchTab('summary');
}

// Tab Switching
function switchTab(tabName) {
  document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
  document.querySelectorAll('.tab-pane').forEach(pane => pane.classList.remove('active'));

  const activeBtn = Array.from(document.querySelectorAll('.tab-btn')).find(btn => btn.innerText.toLowerCase().includes(tabName.toLowerCase()));
  if (activeBtn) activeBtn.classList.add('active');

  const activePane = document.getElementById(`tab-${tabName}`);
  if (activePane) activePane.classList.add('active');
}

// History loading
async function loadHistory() {
  try {
    const res = await fetch('/api/meetings');
    if (!res.ok) return;
    const meetings = await res.json();

    historyList.innerHTML = '';
    if (meetings.length === 0) {
      historyList.innerHTML = '<p style="font-size: 0.8rem; color: var(--text-muted);">No past meetings recorded.</p>';
      return;
    }

    meetings.forEach(m => {
      const div = document.createElement('div');
      div.className = 'history-item';
      div.onclick = () => displayResults(m);
      div.innerHTML = `
        <div class="history-item-name">${escapeHtml(m.filename)}</div>
        <div class="history-item-time">${new Date(m.created_at).toLocaleDateString()}</div>
      `;
      historyList.appendChild(div);
    });
  } catch (e) {
    console.error('Failed to load history:', e);
  }
}

// Copy to clipboard
function copyText(elementId) {
  const text = document.getElementById(elementId).innerText;
  navigator.clipboard.writeText(text);
  alert('Copied to clipboard!');
}

function escapeHtml(text) {
  if (typeof text !== 'string') return text;
  return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

// Initial load
loadHistory();
