const form = document.getElementById("analyze-form");
const fileInput = document.getElementById("resume");
const dropZone = document.getElementById("drop-zone");
const uploadTitle = document.getElementById("upload-title");
const uploadSubtitle = document.getElementById("upload-subtitle");
const jobInput = document.getElementById("job_description");
const charCount = document.getElementById("char-count");
const emptyState = document.getElementById("empty-state");
const loadingState = document.getElementById("loading-state");
const errorState = document.getElementById("error-state");
const resultContent = document.getElementById("result-content");
const submitButton = form.querySelector("button[type='submit']");

function showState(state) {
  [emptyState, loadingState, errorState, resultContent].forEach(el => el.classList.add("hidden"));
  state.classList.remove("hidden");
}
function updateFileLabel(file) {
  if (file) {
    uploadTitle.textContent = file.name;
    uploadSubtitle.textContent = `${(file.size / 1024 / 1024).toFixed(2)} MB · Ready to analyze`;
  } else {
    uploadTitle.textContent = "Drop your resume here";
    uploadSubtitle.innerHTML = 'or <em>browse files</em> from your device';
  }
}
fileInput.addEventListener("change", () => updateFileLabel(fileInput.files[0]));
jobInput.addEventListener("input", () => {
  charCount.textContent = `${jobInput.value.length.toLocaleString()} characters`;
});
["dragenter", "dragover"].forEach(eventName => dropZone.addEventListener(eventName, event => {
  event.preventDefault(); dropZone.classList.add("dragover");
}));
["dragleave", "drop"].forEach(eventName => dropZone.addEventListener(eventName, event => {
  event.preventDefault(); dropZone.classList.remove("dragover");
}));
dropZone.addEventListener("drop", event => {
  const file = event.dataTransfer.files[0];
  if (!file) return;
  const transfer = new DataTransfer(); transfer.items.add(file); fileInput.files = transfer.files;
  updateFileLabel(file);
});

function renderChips(targetId, items, type) {
  const target = document.getElementById(targetId);
  target.innerHTML = "";
  if (!items.length) {
    const chip = document.createElement("span");
    chip.className = "chip neutral";
    chip.textContent = type === "missing" ? "No identified gaps" : "No skill overlap found";
    target.appendChild(chip);
    return;
  }
  items.forEach(item => {
    const chip = document.createElement("span");
    chip.className = `chip ${type === "missing" ? "missing" : ""}`;
    chip.textContent = item;
    target.appendChild(chip);
  });
}
function renderResult(data) {
  document.getElementById("result-filename").textContent = data.filename;
  document.getElementById("score-number").textContent = data.score;
  document.getElementById("score-ring").style.background =
    `conic-gradient(#1d7657 ${data.score * 3.6}deg, #dcebe0 0deg)`;
  document.getElementById("verdict").textContent = data.verdict;
  document.getElementById("summary").textContent = data.summary;
  document.getElementById("text-score").textContent = `${data.text_similarity}%`;
  document.getElementById("skill-score").textContent = `${data.skill_coverage}%`;
  document.getElementById("skill-count").textContent = `${data.matched_skills.length} OF ${data.job_skills.length} IDENTIFIED`;
  renderChips("matched-skills", data.matched_skills, "matched");
  renderChips("missing-skills", data.missing_skills, "missing");
  const list = document.getElementById("suggestions");
  list.innerHTML = "";
  data.suggestions.forEach(text => {
    const li = document.createElement("li"); li.textContent = text; list.appendChild(li);
  });
  showState(resultContent);
}
form.addEventListener("submit", async event => {
  event.preventDefault();
  errorState.textContent = "";
  if (!fileInput.files.length) {
    errorState.textContent = "Please choose a resume file first."; showState(errorState); return;
  }
  if (!jobInput.value.trim()) {
    errorState.textContent = "Please paste a job description."; showState(errorState); return;
  }
  const payload = new FormData(form);
  submitButton.disabled = true;
  submitButton.querySelector("span:first-child").textContent = "Analyzing...";
  showState(loadingState);
  try {
    const response = await fetch("/api/analyze", { method: "POST", body: payload });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Something went wrong.");
    renderResult(data);
  } catch (error) {
    errorState.textContent = error.message || "Unable to connect. Please try again.";
    showState(errorState);
  } finally {
    submitButton.disabled = false;
    submitButton.querySelector("span:first-child").textContent = "Analyze my match";
  }
});
document.getElementById("reset-button").addEventListener("click", () => {
  form.reset(); updateFileLabel(null); charCount.textContent = "0 characters"; showState(emptyState);
});
