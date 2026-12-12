"use strict";

const words = {
  heading:["Capture a discussion","আলোচনা সংগ্রহ করুন"],
  intro:["Only save writing you have permission to use. Review names and reply links before saving.","শুধু অনুমতি পাওয়া লেখা সংরক্ষণ করুন। নাম ও উত্তরের সম্পর্ক যাচাই করুন।"],
  source:["Copied text","কপি করা লেখা"], capture:["Capture clipboard","কপি করা লেখা নিন"],
  sourceNote:["Copy one discussion, then capture or paste it here. The original stays in this tab until you clear or save it.","একটি আলোচনা কপি করে এখানে পেস্ট করুন। মুছে ফেলা বা সেভ করা পর্যন্ত মূল লেখা এই ট্যাবে থাকবে।"],
  ref:["Page for reference only · excluded from CSV","শুধু যাচাইয়ের জন্য পেজের ঠিকানা · CSV-তে যাবে না"],
  clear:["Clear","মুছুন"], segment:["Suggest segments","অংশে ভাগ করুন"],
  collector:["Collector code","সংগ্রাহকের কোড"], group:["Group code (optional)","গ্রুপ কোড (ঐচ্ছিক)"],
  codeNote:["Use the same collector code throughout. Each save adds to the file below.","প্রতিবার একই সংগ্রাহক কোড দিন। প্রতিটি সংগ্রহ নিচের ফাইলে যোগ হবে।"],
  review:["Review segments","অংশগুলো যাচাই করুন"], add:["+ Add segment","+ অংশ যোগ করুন"],
  reviewNote:["Person numbers restart for each post. Check for missed names. Select a name in the text and click Mask name to replace it throughout this post.","প্রতি পোস্টে ব্যক্তির নম্বর নতুন করে শুরু হয়। কোনো নাম রয়ে গেলে লেখায় নামটি নির্বাচন করে নাম ঢাকুন চাপুন।"],
  speaker:["Writer","লেখক"], unnamed:["Unknown writer","লেখক অজানা"],
  mask:["Mask name","নাম ঢাকুন"], selectName:["Select the name in a segment first.","আগে অংশটির মধ্যে নাম নির্বাচন করুন।"],
  empty:["Your segments will appear here","লেখার অংশগুলো এখানে দেখা যাবে"],
  emptyNote:["Try a blank line between comments. You can also use labels such as Title: or মন্তব্য: before the text.","মন্তব্যের মাঝে একটি ফাঁকা লাইন রাখতে পারেন। লেখার আগে শিরোনাম: বা Comment: লিখেও ভাগ করতে পারেন।"],
  confirm:["Add these segments to the same CSV","এই অংশগুলো একই CSV ফাইলে যোগ করুন"],
  undo:["Undo last change","শেষ পরিবর্তন ফেরান"], save:["Save to CSV","CSV-তে সেভ করুন"],
  checking:["Checking Python","পাইথন যাচাই হচ্ছে"], connected:["Local Python connected","স্থানীয় পাইথন সংযুক্ত"],
  offline:["Setup needed","সেটআপ প্রয়োজন"], missing:["Chrome could not reach Python. Run the installer in the project folder, then try again. Your draft is still here.","পাইথনের সঙ্গে সংযোগ হয়নি। প্রকল্পের ইনস্টলার চালিয়ে আবার চেষ্টা করুন। খসড়া এখানেই আছে।"],
  clipboard:["Clipboard unavailable. Paste plain text into the box, then choose Suggest segments.","ক্লিপবোর্ড পড়া যায়নি। বক্সে লেখা পেস্ট করে অংশে ভাগ করুন।"],
  discard:["Discard the current draft?","বর্তমান খসড়া মুছে ফেলবেন?"],
  replace:["Replace your reviewed segments with new suggestions?","নতুন বিভাজন দিয়ে বর্তমান অংশগুলো বদলাবেন?"],
  changed:["The source changed. Suggest segments again to include the changes.","মূল লেখা বদলেছে। পরিবর্তন যোগ করতে আবার ভাগ করুন।"],
  privacy:["Check for contact information or links. Also check names manually.","যোগাযোগের তথ্য, লিংক ও নাম যাচাই করে সরিয়ে ফেলুন।"],
  omitted:["Possible interface lines excluded","সম্ভাব্য ইন্টারফেসের লেখা বাদ গেছে"],
  title:["Title","শিরোনাম"], body:["Post body","মূল লেখা"], comment:["Comment","মন্তব্য"], reply:["Reply","উত্তর"],
  undetermined:["Language unsure","ভাষা অনিশ্চিত"], bn:["Bengali","বাংলা"], en:["English","ইংরেজি"], mixed:["Mixed","মিশ্র"], other:["Other","অন্যান্য"],
  parent:["Reply to","উত্তর যাকে"], unknown:["Parent unknown","কাকে উত্তর অজানা"],
  section:["Section","অংশের ধরন"], language:["Language","ভাষা"], text:["Text","লেখা"],
  split:["Split at cursor","কার্সর থেকে ভাগ"], join:["Join above","আগেরটির সঙ্গে জুড়ুন"], remove:["Remove","বাদ দিন"],
  choose:["Place the cursor between two parts of the text before splitting.","ভাগ করার আগে দুই অংশের মাঝখানে কার্সর রাখুন।"],
  saved:["Saved segments","সংরক্ষিত অংশ"], already:["Previously saved segments","আগেই সংরক্ষিত অংশ"],
  emptyPart:["Fill or remove the empty segment.","খালি অংশে লিখুন বা সেটি বাদ দিন।"],
  busy:["Saving…","সেভ হচ্ছে…"]
};
const el = id => document.getElementById(id);
let bengali = localStorage.getItem("interface") === "bn";
const t = key => words[key][bengali ? 1 : 0];
const host = "org.discoursemarkers.capture";
let parts = [], historyStack = [], omitted = [], sourceAtSplit = "", folder = "", filename = "";
let captureID = crypto.randomUUID(), busy = false, connected = null;
const current = () => parts.length || el("raw").value.length;
const newPart = (section, text="", person="") => ({id:crypto.randomUUID(), section, text, person, language:"undetermined", parent:""});
function error(message="") {
  el("error").textContent = message;
  el("error").hidden = !message;
}
function status(value) {
  connected = value;
  el("status").textContent = t(value === null ? "checking" : value ? "connected" : "offline");
  el("status").classList.toggle("ready", !!value);
}
function destination() {
  const code = el("collector").value.trim().toUpperCase();
  el("destination").textContent = folder ? folder + (folder.includes("\\") ? "\\" : "/") + (filename || "corpus-" + code + ".csv") : "";
}
async function request(payload) {
  let response;
  try {
    response = await chrome.runtime.sendNativeMessage(host, payload);
  } catch {
    status(false);
    throw new Error(t("missing"));
  }
  status(true);
  if (!response?.ok) throw new Error(response?.error || t("missing"));
  return response;
}
function displayLanguage() {
  document.documentElement.lang = bengali ? "bn" : "en";
  document.querySelectorAll("[data-t]").forEach(node => node.textContent = t(node.dataset.t));
  el("lang").textContent = bengali ? "English" : "বাংলা";
  el("lang").lang = bengali ? "en" : "bn";
  status(connected);
  render();
}
function buttons() {
  const dirty = sourceAtSplit !== el("raw").value;
  el("save").disabled = busy || !el("confirm").checked || !parts.length || dirty;
  el("segment").disabled = !el("raw").value.trim() || busy;
  el("undo").disabled = !historyStack.length || busy;
  el("add").disabled = dirty;
  el("empty").hidden = !!parts.length;
  const warning = dirty && parts.length ? t("changed") :
    parts.some(p => /https?:\/\/|www\.|@\S+|[\d০-৯](?:[ .()-]?[\d০-৯]){8}/iu.test(p.text)) ? t("privacy") : "";
  el("warn").hidden = !warning;
  el("warn").textContent = warning;
}
function modified() {
  el("success").hidden = true;
  error();
  buttons();
}
function lock(value) {
  busy = value;
  el("editor").inert = value;
  el("lang").disabled = value;
  buttons();
}
function remember() {
  historyStack.push(structuredClone({parts, omitted, sourceAtSplit}));
  if (historyStack.length > 15) historyStack.shift();
}
function edit(change) {
  remember();
  change();
  modified();
  render();
}
function node(tag, cls, text) {
  const item = document.createElement(tag);
  item.className = cls;
  if (text !== undefined) item.textContent = text;
  return item;
}
function selection(label, options, value, change) {
  const field = node("select","");
  field.setAttribute("aria-label", label);
  for (const [key, name] of options) field.add(new Option(name,key));
  field.value = value;
  field.onchange = () => edit(() => change(field.value));
  return field;
}
const choices = keys => keys.map(key => [key,t(key)]);
function control(label, action, disabled=false) {
  const b = node("button","link", t(label));
  b.onclick = action;
  b.disabled = disabled;
  return b;
}
function fit(area) {
  area.style.height = "auto";
  area.style.height = Math.min(area.scrollHeight + 4, 380) + "px";
}
function people() {
  const ids = new Set();
  for (const p of parts) {
    if (p.person) ids.add(p.person);
    for (const match of p.text.matchAll(/\bPerson [1-9]\d{0,3}\b/g)) ids.add(match[0]);
  }
  const labels = [...ids].sort((a,b) => Number(a.slice(7))-Number(b.slice(7)));
  let number = 1;
  while (ids.has("Person "+number)) number++;
  return {labels, next:"Person "+number};
}
function maskName(area) {
  const name = area.value.slice(area.selectionStart,area.selectionEnd).trim();
  if (!name || name.includes("\n") || name.length > 100) return error(t("selectName"));
  const label = people().next;
  const escaped = name.replace(/[.*+?^$()|[\]\\]/g, "\\$&");
  const header = new RegExp("^\\s*"+escaped+"[ \\t]*(?:\\r?\\n|[:：][ \\t]*)","iu");
  const mention = new RegExp("(?<![\\p{L}\\p{M}\\p{N}_])@?"+escaped+"(?![\\p{L}\\p{M}\\p{N}_])","giu");
  edit(() => {
    for (const part of parts) {
      if (!part.person && header.test(part.text)) {
        part.person = label;
        part.text = part.text.replace(header,"");
      }
      part.text = part.text.replace(mention,label);
    }
  });
}
function render() {
  el("parts").replaceChildren();
  el("count").textContent = parts.length ? String(parts.length) : "";
  el("omitted").hidden = !omitted.length;
  el("omittedTitle").textContent = t("omitted") + " (" + omitted.length + ")";
  el("skipped").textContent = omitted.join("\n");
  const fragment = document.createDocumentFragment();
  const {labels,next} = people();
  const speakers = [["",t("unnamed")],...labels.map(s => [s,s]),[next,"+ "+next]];
  const parents = [["", t("unknown")]];
  parts.forEach((p,i) => {
    const number = "#" + (i+1);
    const card = node("div","part");
    const head = node("div","parthead");
    const speaker = selection(t("speaker")+" "+number,speakers,p.person,value => {p.person = value;});
    speaker.className = "person";
    head.append(node("strong","",number),
      selection(t("section")+" "+number, choices(["title","body","comment","reply"]), p.section,
        value => {p.section = value; p.parent = "";}),
      speaker,
      selection(t("language")+" "+number, choices(["undetermined","bn","en","mixed","other"]),p.language,
        value => {p.language = value;}));
    if (p.section === "reply") {
      if (!parents.some(([key]) => key === p.parent)) p.parent = "";
      head.append(selection(t("parent")+" "+number, parents, p.parent, value => {p.parent = value;}));
    }
    if (["comment","reply"].includes(p.section)) parents.push([p.id, t("parent")+" "+number]);
    const area = node("textarea","");
    area.rows = 2;
    area.dir = "auto";
    area.spellcheck = false;
    area.autocomplete = "off";
    area.setAttribute("aria-label",t("text")+" "+number);
    area.value = p.text;
    let remembered = false;
    area.onfocus = () => {remembered = false;};
    area.oninput = () => {
      if (!remembered) remember();
      remembered = true;
      p.text = area.value;
      modified();
      fit(area);
    };
    const actions = node("div","actions");
    actions.append(control("split", () => {
      const cut = area.selectionStart;
      const a = p.text.slice(0,cut), b = p.text.slice(cut);
      if (!a.trim() || !b.trim()) return error(t("choose"));
      edit(() => {
        p.text = a;
        parts.splice(i+1,0,newPart(p.section === "title" ? "body" : "comment",b,p.section === "title" ? p.person : ""));
      });
    }), control("join", () => edit(() => {
      const above = parts[i-1];
      above.text += "\n" + p.text;
      parts.splice(i,1);
      for (const item of parts) if (item.parent === p.id) item.parent = above.id;
    }), i===0), control("mask", () => maskName(area)),
    control("remove", () => edit(() => parts.splice(i,1))));
    card.append(head,area,actions);
    fragment.append(card);
  });
  el("parts").append(fragment);
  document.querySelectorAll(".part textarea").forEach(fit);
  buttons();
}
function reset() {
  parts = []; historyStack = []; omitted = []; sourceAtSplit = "";
  captureID = crypto.randomUUID();
  el("raw").value = "";
  el("url").textContent = "";
  el("refBlock").hidden = true;
  el("success").hidden = true;
  el("editor").hidden = false;
  modified();
  render();
}
async function segment() {
  const text = el("raw").value;
  if (!text.trim() || (parts.length && !confirm(t("replace")))) return;
  error();
  lock(true);
  try {
    const result = await request({action:"segment", text});
    edit(() => {
      parts = result.segments.map(s => newPart(s.section,s.text,s.person));
      omitted = result.omitted;
      sourceAtSplit = text;
    });
  } catch (err) {error(err.message);}
  finally {lock(false);}
}
async function capture(keepReference=false) {
  if (busy || (current() && !confirm(t("discard")))) return;
  let text;
  try {
    text = await navigator.clipboard.readText();
    if (!text.trim()) throw new Error();
  } catch {
    error(t("clipboard"));
    el("raw").focus();
    return;
  }
  const ref = keepReference ? el("url").textContent : "";
  reset();
  el("url").textContent = ref;
  el("refBlock").hidden = !ref;
  el("raw").value = text;
  await segment();
}
async function save() {
  if (busy || el("save").disabled) return;
  const empty = parts.findIndex(p => !p.text.trim());
  if (empty !== -1) {
    error(t("emptyPart")+" #"+(empty+1));
    document.querySelectorAll(".part textarea")[empty].focus();
    return;
  }
  const collector = el("collector").value.trim().toUpperCase();
  const segments = parts.map(p => ({
    section:p.section, text:p.text, language:p.language, person:p.person,
    parent:p.parent ? parts.findIndex(other => other.id === p.parent)+1 : null
  }));
  lock(true);
  el("save").textContent = t("busy");
  try {
    const result = await request({action:"save", capture_id:captureID, collector,
      group:el("group").value.trim().toUpperCase(), reviewed:el("confirm").checked, segments});
    localStorage.setItem("collector",collector);
    reset();
    filename = result.path.split(/[\\/]/).pop();
    destination();
    el("success").hidden = false;
    el("saved").textContent = t(result.existing ? "already" : "saved") + " · " + result.count;
    el("filepath").textContent = result.path;
    window.scrollTo(0,0);
  } catch (err) {error(err.message);}
  finally {
    lock(false);
    el("save").textContent = t("save");
    if (!current()) el("raw").focus({preventScroll:true});
  }
}
el("collector").value = localStorage.getItem("collector") || "C" + crypto.randomUUID().slice(0,6).toUpperCase();
el("collector").oninput = () => {modified(); destination();};
el("group").oninput = modified;
el("raw").oninput = modified;
el("paste").onclick = () => capture(false);
el("segment").onclick = segment;
el("clear").onclick = () => {if (!current() || confirm(t("discard"))) reset();};
el("save").onclick = save;
el("undo").onclick = () => {
  if (!historyStack.length) return;
  ({parts, omitted, sourceAtSplit} = historyStack.pop());
  modified(); render();
};
el("add").onclick = () => {
  edit(() => parts.push(newPart(parts.length ? "comment" : "body")));
  el("parts").lastElementChild.querySelector("textarea").focus();
};
el("lang").onclick = () => {
  bengali = !bengali;
  localStorage.setItem("interface",bengali ? "bn" : "en");
  displayLanguage();
};
window.addEventListener("beforeunload", e => {
  if (current()) {e.preventDefault(); e.returnValue = true;}
});
async function acceptTicket(ticket) {
  const entry = await chrome.runtime.sendMessage({ticket}).catch(() => null);
  history.replaceState(null,"",location.pathname);
  if (entry) {
    el("url").textContent = entry.reference;
    el("refBlock").hidden = !entry.reference;
    if (!document.hasFocus()) await new Promise(resolve => setTimeout(resolve,120));
    if (document.hasFocus()) await capture(true);
    else error(t("clipboard"));
  }
}
async function init() {
  displayLanguage();
  const ticket = location.hash.slice(1);
  if (ticket) await acceptTicket(ticket);
  const tab = await chrome.tabs.getCurrent();
  chrome.runtime.onMessage.addListener((request, sender, respond) => {
    if (sender.id !== chrome.runtime.id || request.action !== "reuse" || request.tabId !== tab?.id) return;
    if (busy || current()) { respond(false); return; }
    chrome.tabs.update(tab.id,{active:true}).then(() => {
      respond(true);
      return acceptTicket(request.ticket);
    }, () => respond(false));
    return true;
  });
  try {
    const result = await request({action:"status"});
    folder = result.directory;
    filename = result.filename || "";
    if (filename && !localStorage.getItem("collector") && !el("collector").matches(":focus")) {
      el("collector").value = filename.slice(7,-4);
    }
    if (!localStorage.getItem("collector")) localStorage.setItem("collector",el("collector").value);
    destination();
  } catch (err) {error(err.message);}
}
init();
