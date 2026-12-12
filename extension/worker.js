// Each toolbar click issues a short-lived, single-use ticket. A reload or a
// restored tab must never capture whatever happens to be on the clipboard.
const pending = new Map();
async function openCapture(tab) {
  const ticket = crypto.randomUUID();
  let reference = "";
  try {
    const url = new URL(tab.url);
    if (url.protocol === "https:" && /(^|\.)facebook\.com$/.test(url.hostname)) {
      reference = url.origin + url.pathname; // drop tracking queries and fragments
    }
  } catch { /* restricted or unavailable tab */ }
  pending.set(ticket, { reference, expires: Date.now() + 10000 });
  setTimeout(() => pending.delete(ticket), 10000);
  // Reuse a ready editor in this window. Never navigate over an unsaved draft.
  const review = chrome.runtime.getURL("review.html");
  if (chrome.runtime.getContexts && tab.windowId !== undefined) {
    const tabs = await chrome.runtime.getContexts({
      contextTypes:["TAB"], documentUrls:[review], windowIds:[tab.windowId]
    }).catch(() => []);
    for (const target of tabs) {
      const used = await chrome.runtime.sendMessage({
        action:"reuse", tabId:target.tabId, ticket
      }).catch(() => false);
      if (used) return;
    }
  }
  chrome.tabs.create({ url: chrome.runtime.getURL("review.html#" + ticket) });
}
chrome.action.onClicked.addListener(openCapture);
chrome.runtime.onMessage.addListener((request, sender, respond) => {
  if (sender.id !== chrome.runtime.id || sender.url?.split("#")[0] !== chrome.runtime.getURL("review.html")) return;
  const entry = pending.get(request.ticket);
  pending.delete(request.ticket);
  respond(entry && entry.expires > Date.now() ? { reference: entry.reference } : null);
});
