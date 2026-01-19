// Popup script for Decision Memory Capture extension

const contextEl = document.getElementById('context');
const apiUrlEl = document.getElementById('apiUrl');
const userIdEl = document.getElementById('userId');
const extractBtn = document.getElementById('extractBtn');
const statusEl = document.getElementById('status');

let extractedDecision = null;
let currentUserId = null;

// Generate UUID v4
function generateUUID() {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
    const r = Math.random() * 16 | 0;
    const v = c === 'x' ? r : (r & 0x3 | 0x8);
    return v.toString(16);
  });
}

// Create or get a user
async function ensureUser(apiUrl) {
  if (currentUserId) return currentUserId;
  
  try {
    // Try to create a new user
    const email = `user_${generateUUID().split('-')[0]}@decisionmemory.local`;
    const response = await fetch(`${apiUrl}/api/users`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        email: email,
        name: 'Decision Memory User',
        avatar_url: ''
      }),
      mode: 'cors'
    });
    
    if (response.ok) {
      const user = await response.json();
      currentUserId = user.id;
      userIdEl.value = currentUserId;
      chrome.storage.sync.set({ userId: currentUserId });
      console.log('User created:', currentUserId);
      return currentUserId;
    } else {
      throw new Error('Failed to create user');
    }
  } catch (error) {
    console.error('Error ensuring user:', error);
    throw error;
  }
}

// Load saved settings
chrome.storage.sync.get(['apiUrl', 'userId'], (result) => {
  if (result.apiUrl) apiUrlEl.value = result.apiUrl;
  if (result.userId) {
    userIdEl.value = result.userId;
    currentUserId = result.userId;
  }
});

// Load selected text
chrome.storage.local.get(['selectedText'], (result) => {
  if (result.selectedText) {
    contextEl.value = result.selectedText;
  }
});

// Get page context when popup opens
chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
  if (tabs && tabs[0]) {
    chrome.tabs.sendMessage(
      tabs[0].id,
      { type: 'EXTRACT_CONTEXT' },
      (response) => {
        if (chrome.runtime.lastError) {
          console.log('Content script not available on this page');
          return;
        }
        if (response && response.context && !contextEl.value) {
          contextEl.value = response.context.substring(0, 1000);
        }
      }
    );
  }
});

extractBtn.addEventListener('click', async () => {
  if (!contextEl.value.trim()) {
    showStatus('Please provide context', 'error');
    return;
  }

  if (!apiUrlEl.value.trim()) {
    showStatus('Please configure API URL', 'error');
    return;
  }
  
  // Use current user ID or generate one
  if (!currentUserId && userIdEl.value.trim()) {
    currentUserId = userIdEl.value.trim();
  } else if (!currentUserId) {
    currentUserId = generateUUID();
    userIdEl.value = currentUserId;
  }

  showStatus('Extracting with AI...', 'loading');
  extractBtn.disabled = true;

  try {
    const response = await fetch(`${apiUrlEl.value}/api/ai/extract-decision`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ context: contextEl.value }),
    });

    if (!response.ok) throw new Error('Failed to extract decision');

    extractedDecision = await response.json();
    showStatus('✓ Decision extracted!', 'success');

    // Log extracted data for debugging
    console.log('Extracted decision:', extractedDecision);
  } catch (error) {
    showStatus(`Error: ${error.message}`, 'error');
  } finally {
    extractBtn.disabled = false;
  }
});

captureBtn.addEventListener('click', async () => {

function showStatus(message, type) {
  statusEl.textContent = message;
  statusEl.className = `status ${type}`;
}
