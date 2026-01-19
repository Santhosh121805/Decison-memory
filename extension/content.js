// Content script for extracting decision context from various platforms

function extractSlackContext() {
  const messages = document.querySelectorAll('[data-qa="virtual-list-item"]');
  let context = "";

  messages.forEach((msg) => {
    const text = msg.innerText;
    context += text + "\n";
  });

  return context;
}

function extractGitHubContext() {
  const issueTitle = document.querySelector("[data-test-selector='issue-title']")?.innerText;
  const issueBody = document.querySelector(".markdown-body")?.innerText;
  const comments = Array.from(document.querySelectorAll(".comment-body .markdown-body"))
    .map((c) => c.innerText)
    .join("\n");

  return `${issueTitle}\n\n${issueBody}\n\nComments:\n${comments}`;
}

function extractPageContext() {
  const title = document.title;
  const body = document.body.innerText.substring(0, 2000); // Limit to 2000 chars
  return `${title}\n\n${body}`;
}

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.type === "EXTRACT_CONTEXT") {
    let context = "";

    if (window.location.hostname.includes("slack")) {
      context = extractSlackContext();
    } else if (window.location.hostname.includes("github")) {
      context = extractGitHubContext();
    } else {
      context = extractPageContext();
    }

    sendResponse({ context });
  }
});

// Add context menu listener
document.addEventListener("contextmenu", () => {
  const selection = window.getSelection().toString();
  if (selection && chrome.runtime) {
    chrome.runtime.sendMessage({
      type: "CONTEXT_MENU_CLICKED",
      selection,
    }).catch((error) => {
      console.log("Message send error (expected if popup not open):", error);
    });
  }
});
