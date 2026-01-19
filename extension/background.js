// Background service worker for Decision Memory Capture extension

// Create context menu item only if it doesn't exist
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.removeAll(() => {
    chrome.contextMenus.create({
      id: "capture-decision",
      title: "Capture as Decision",
      contexts: ["selection", "link", "page"],
    });
  });
});

chrome.contextMenus.onClicked.addListener((info, tab) => {
  if (info.menuItemId === "capture-decision") {
    const selectedText = info.selectionText || info.linkUrl || "";
    chrome.storage.local.set({ selectedText });
    chrome.action.openPopup();
  }
});

// Listen for messages from content script
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.type === "GET_PAGE_CONTEXT") {
    sendResponse({
      title: sender.url,
      url: sender.url,
      selection: request.selection,
    });
  } else if (request.type === "CONTEXT_MENU_CLICKED") {
    // Store context for popup to access
    chrome.storage.local.set({
      selectedText: request.selection,
      pageUrl: sender.url,
      pageTitle: sender.url,
    });
  }
  sendResponse({ success: true });
});
