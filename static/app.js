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

// Grammar check: runs only when the writer presses the button.
const grammar = document.querySelector("[data-grammar]");
grammar?.addEventListener("click", async () => {
  const text = grammar.form.elements.body.value.trim();
  const list = document.querySelector("[data-issues]");
  if (!text) return;
  grammar.disabled = true;
  list.replaceChildren();
  const add = (line) => { const li = document.createElement("li"); li.textContent = line; list.append(li); };
  try {
    const response = await fetch("https://api.languagetool.org/v2/check", {
      method: "POST", body: new URLSearchParams({ text, language: "en-US", motherTongue: "ru" }),
    });
    if (!response.ok) throw new Error(response.status);
    const { matches } = await response.json();
    for (const m of matches.slice(0, 20)) {
      const wrong = text.slice(m.offset, m.offset + m.length);
      const fix = m.replacements.slice(0, 3).map((r) => r.value).join(", ");
      add(`“${wrong}”: ${m.message}${fix ? ` → ${fix}` : ""}`);
    }
    if (!matches.length) add(grammar.dataset.none);
  } catch { add(grammar.dataset.error); }
  grammar.disabled = false;
});

// Scripted role-play.
const scene = document.querySelector("[data-roleplay]");
if (scene) {
  const lines = JSON.parse(scene.dataset.roleplay);
  const form = document.querySelector("[data-turn]");
  let turn = 0;
  const bubble = (kind, text, listen) => {
    const div = document.createElement("div");
    div.className = `bubble ${kind}`;
    div.textContent = text;
    if (listen) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "quiet small";
      button.dataset.say = listen;
      button.textContent = scene.dataset.listen;
      div.append(" ", button);
    }
    scene.append(div);
  };
  bubble("hello", lines[0][0], lines[0][0]);
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    bubble("reply", form.elements.answer.value);
    bubble("hello", `${scene.dataset.sample}: ${lines[turn][1]}`, lines[turn][1]);
    turn += 1;
    form.reset();
    if (turn < lines.length) bubble("hello", lines[turn][0], lines[turn][0]);
    else { bubble("hello", scene.dataset.done); form.hidden = true; }
  });
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (Recognition) {
    const speak = form.querySelector("[data-speak]");
    speak.hidden = false;
    speak.addEventListener("click", () => {
      const listener = new Recognition();
      listener.lang = "en-US";
      listener.onresult = (e) => { form.elements.answer.value = e.results[0][0].transcript; };
      listener.onerror = () => { speak.hidden = true; };
      listener.start();
    });
  }
}

// One-to-one video. The tutor makes the offer; the student answers.
const call = document.querySelector("[data-call]");
if (call) {
  const $ = (name) => call.querySelector(`[data-${name}]`);
  const caller = Boolean(call.dataset.caller);
  let peer, media, timer, last = 0, fresh = true, round = "";
  const state = (text) => { $("state").textContent = text; };
  const post = async (data) => {
    const body = new URLSearchParams({ csrf: call.dataset.csrf, data: JSON.stringify(data), fresh: fresh ? "1" : "0" });
    fresh = false;
    await fetch(call.dataset.call, { method: "POST", body });
  };
  // Send the description once network candidates are gathered (or after 3 s).
  const gathered = () => new Promise((done) => {
    if (peer.iceGatheringState === "complete") return done();
    peer.addEventListener("icegatheringstatechange", () => peer.iceGatheringState === "complete" && done());
    setTimeout(done, 3000);
  });
  const connect = () => {
    peer?.close();
    peer = new RTCPeerConnection({ iceServers: [{ urls: "stun:stun.l.google.com:19302" }] });
    media.getTracks().forEach((track) => peer.addTrack(track, media));
    peer.ontrack = (e) => { $("remote").srcObject = e.streams[0]; };
    peer.onconnectionstatechange = () => {
      if (peer.connectionState === "connected") state(call.dataset.on);
      if (peer.connectionState === "failed") state(call.dataset.fail);
    };
  };
  const offer = async () => {
    connect();
    await peer.setLocalDescription(await peer.createOffer());
    await gathered();
    // A round number lets us ignore answers to an older offer.
    round = `${Date.now()}`;
    await post({ type: "offer", sdp: peer.localDescription.sdp, round });
  };
  const poll = async () => {
    try {
      const messages = await (await fetch(`${call.dataset.call}?after=${last}`)).json();
      for (const m of messages) {
        last = m.id;
        const data = JSON.parse(m.data);
        // "ready" means the student has just arrived, so the tutor offers again.
        if (data.type === "ready" && caller) await offer();
        if (data.type === "offer" && !caller) {
          connect();
          await peer.setRemoteDescription(data);
          await peer.setLocalDescription(await peer.createAnswer());
          await gathered();
          await post({ type: "answer", sdp: peer.localDescription.sdp, round: data.round });
        }
        if (data.type === "answer" && caller && data.round === round && peer.signalingState === "have-local-offer") await peer.setRemoteDescription(data);
      }
    } catch { /* try again on the next round */ }
    if (media) timer = setTimeout(poll, 1500);
  };
  $("start").addEventListener("click", async () => {
    try { media = await navigator.mediaDevices.getUserMedia({ video: true, audio: true }); }
    catch { state(call.dataset.nocam); return; }
    $("local").srcObject = media;
    $("start").hidden = true; $("mute").hidden = false; $("hang").hidden = false;
    state(call.dataset.wait);
    if (caller) await offer(); else await post({ type: "ready" });
    poll();
  });
  $("mute").addEventListener("click", () => media.getAudioTracks().forEach((t) => { t.enabled = !t.enabled; }));
  $("hang").addEventListener("click", () => {
    clearTimeout(timer); peer?.close(); media.getTracks().forEach((t) => t.stop()); media = null;
    location.reload();
  });
}
