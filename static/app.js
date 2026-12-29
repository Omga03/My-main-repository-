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
