// Listen buttons use the phone's built-in English voice.
document.addEventListener("click", (e) => {
  const button = e.target.closest("[data-say]");
  if (!button || !window.speechSynthesis) return;
  const speech = new SpeechSynthesisUtterance(button.dataset.say);
  speech.lang = "en-US";
  speech.rate = 0.9;
  speechSynthesis.cancel();
  speechSynthesis.speak(speech);
});
document.addEventListener("submit", (e) => {
  const question = e.target.dataset.confirm;
  if (question && !confirm(question)) e.preventDefault();
});
// Voice recording fills the same file field as a manual attachment.
const record = document.querySelector("[data-record]");
if (record && window.MediaRecorder && navigator.mediaDevices) {
  const form = record.closest("form");
  let recorder;
  record.hidden = false;
  record.addEventListener("click", async () => {
    if (recorder?.state === "recording") return recorder.stop();
    let stream;
    try { stream = await navigator.mediaDevices.getUserMedia({ audio: true }); }
    catch { record.hidden = true; return; }
    const parts = [];
    recorder = new MediaRecorder(stream);
    recorder.ondataavailable = (e) => parts.push(e.data);
    recorder.onstop = () => {
      const type = recorder.mimeType.split(";")[0];
      const ext = type.includes("mp4") ? "m4a" : type.includes("ogg") ? "ogg" : "webm";
      const file = new File(parts, `voice.${ext}`, { type });
      const transfer = new DataTransfer();
      transfer.items.add(file);
      form.querySelector("[name=audio]").files = transfer.files;
      const preview = form.querySelector("[data-preview]");
      preview.src = URL.createObjectURL(file);
      preview.hidden = false;
      stream.getTracks().forEach((track) => track.stop());
      record.textContent = record.dataset.start;
    };
    recorder.start();
    record.textContent = record.dataset.stop;
  });
}

// Word-order questions: tap words to build the sentence.
document.addEventListener("click", (e) => {
  const chip = e.target.closest("[data-chip]");
  const clear = e.target.closest("[data-clear]");
  if (chip) {
    const input = chip.closest("form").elements[chip.dataset.chip];
    input.value = `${input.value} ${chip.textContent}`.trim();
    chip.disabled = true;
  }
  if (clear) {
    const field = clear.closest("fieldset");
    field.querySelector("input").value = "";
    field.querySelectorAll("[data-chip]").forEach((c) => { c.disabled = false; });
  }
});
// Writing drafts: live word count, kept on this device.
const draft = document.querySelector("[data-draft]");
if (draft) {
  const count = document.querySelector("[data-count]");
  const update = () => { count.textContent = (draft.value.match(/[A-Za-z']+/g) || []).length; };
  try { if (!draft.value) draft.value = localStorage.getItem(draft.dataset.draft) || ""; } catch {}
  draft.addEventListener("input", () => {
    update();
    try { localStorage.setItem(draft.dataset.draft, draft.value); } catch {}
  });
  update();
}
// Textbook search in the Open Library catalog.
const finder = document.querySelector("[data-finder]");
if (finder) {
  finder.addEventListener("submit", async (e) => {
    e.preventDefault();
    const list = document.querySelector("[data-results]");
    const status = document.querySelector("[data-status]");
    const since = Number(finder.elements.since.value);
    const q = `${finder.elements.q.value} language:eng first_publish_year:[${since} TO ${new Date().getFullYear()}]`;
    const params = new URLSearchParams({ q, sort: "new", limit: "15", fields: "key,title,author_name,first_publish_year" });
    list.replaceChildren();
    status.textContent = "…";
    try {
      const response = await fetch(`https://openlibrary.org/search.json?${params}`);
      if (!response.ok) throw new Error(response.status);
      const { docs } = await response.json();
      status.textContent = docs.length ? "" : finder.dataset.none;
      for (const book of docs) {
        const card = document.createElement("article");
        card.className = "card";
        const link = document.createElement("a");
        link.href = `https://openlibrary.org${book.key}`;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = book.title;
        const meta = document.createElement("p");
        meta.className = "meta";
        meta.textContent = [book.author_name?.slice(0, 2).join(", "), book.first_publish_year].filter(Boolean).join(", ");
        card.append(link, meta);
        list.append(card);
      }
    } catch { status.textContent = finder.dataset.error; }
  });
}

// Front page sample question.
const demo = document.querySelector("[data-demo]");
demo?.addEventListener("click", (e) => {
  const pick = e.target.closest("[data-pick]");
  if (pick) demo.querySelector("[data-verdict]").textContent = demo.dataset[pick.dataset.pick === "1" ? "right" : "wrong"];
});

// Lesson builder helpers.
document.addEventListener("click", (e) => {
  const insert = e.target.closest("[data-insert]");
  if (insert) {
    const box = document.querySelector("[name=source]");
    box.value = `${box.value.trim()}\n\n${insert.dataset.insert}`.trim();
    box.focus();
  }
  const copy = e.target.closest("[data-copy]");
  if (copy) {
    const source = document.getElementById(copy.dataset.copy);
    source.select();
    navigator.clipboard?.writeText(source.value).catch(() => {});
  }
});
// Chat: check for new messages without losing anything being written.
const live = document.querySelector("[data-live]");
if (live) {
  const button = document.querySelector("[data-new]");
  button.addEventListener("click", () => location.reload());
  setInterval(async () => {
    if (document.hidden) return;
    try {
      const { latest } = await (await fetch(live.dataset.live)).json();
      if (latest <= Number(live.dataset.last)) return;
      const form = document.querySelector("form[enctype]");
      const busy = form.elements.body.value || form.elements.audio.files.length
        || [...document.querySelectorAll("audio")].some((a) => !a.paused);
      if (busy) button.hidden = false;
      else location.reload();
    } catch { /* offline: try again later */ }
  }, 10000);
}
