const API_BASE = window.API_BASE || (window.location.port === "5173" ? "http://127.0.0.1:8000" : window.location.origin);

const form = document.getElementById("analysis-form");
const statusEl = document.getElementById("status");
const submitBtn = document.getElementById("submit-btn");
const fillSampleBtn = document.getElementById("fill-sample");
const scorePill = document.getElementById("score-pill");
const matchScoreEl = document.getElementById("match-score");
const gapCountEl = document.getElementById("gap-count");
const gapSummaryEl = document.getElementById("gap-summary");
const gapListEl = document.getElementById("gap-list");
const jobDescriptionEl = document.getElementById("job-description");
const resumeTextEl = document.getElementById("resume-text");
const resumeFileEl = document.getElementById("resume-file");
const modeButtons = document.querySelectorAll(".mode-btn");
const modeSections = document.querySelectorAll(".mode-section");

let activeMode = "text";

const sampleResume = `Experienced full-stack developer with 4+ years building web apps using JavaScript, React, Node.js, Python, and PostgreSQL. Comfortable working with REST APIs, Docker, Git, and cloud workflows.`;

const sampleJob = `Looking for a Full-Stack Developer with strong React, Node.js, and PostgreSQL experience. Docker and AWS familiarity are preferred. Strong communication skills and experience with REST APIs are required.`;

function setStatus(message, isError = false) {
  statusEl.textContent = message;
  statusEl.classList.toggle("error", isError);
}

function setLoading(isLoading) {
  submitBtn.disabled = isLoading;
  submitBtn.textContent = isLoading ? "Analyzing..." : "Analyze";
}

function setMode(mode) {
  activeMode = mode;

  modeButtons.forEach((button) => {
    button.classList.toggle("active", button.dataset.mode === mode);
  });

  modeSections.forEach((section) => {
    section.classList.toggle("active", section.id === `${mode}-mode`);
  });
}

function renderEmptyState() {
  gapListEl.className = "gap-list empty";
  gapListEl.innerHTML = '<div class="empty-state">Results will appear here after you analyze a resume.</div>';
  scorePill.textContent = "--%";
  matchScoreEl.textContent = "No analysis yet";
  gapCountEl.textContent = "0";
  gapSummaryEl.textContent = "Run an analysis to see prioritized gaps.";
}

function renderResults(data) {
  const matchScore = Number(data.match_score ?? 0);
  const gaps = Array.isArray(data.missing_skills) ? data.missing_skills : [];

  scorePill.textContent = `${matchScore.toFixed(1)}%`;
  matchScoreEl.textContent = `${matchScore.toFixed(2)}%`;
  gapCountEl.textContent = String(data.total_gaps_found ?? gaps.length);
  gapSummaryEl.textContent = gaps.length
    ? "Ranked by how often each skill appears in the job description."
    : "No missing skills found against the current keyword list.";

  if (!gaps.length) {
    gapListEl.className = "gap-list empty";
    gapListEl.innerHTML = '<div class="empty-state">No missing skills detected for this comparison.</div>';
    return;
  }

  gapListEl.className = "gap-list";
  gapListEl.innerHTML = gaps
    .map(
      (gap) => `
        <article class="gap-card">
          <div class="gap-card-top">
            <div class="skill-name">${escapeHtml(gap.skill)}</div>
            <div class="mentions">${gap.mentions_in_job} mention${gap.mentions_in_job === 1 ? "" : "s"}</div>
          </div>
          <a class="resource-link" href="${escapeAttribute(gap.resource)}" target="_blank" rel="noreferrer">
            Learn more
          </a>
        </article>
      `,
    )
    .join("");
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function escapeAttribute(value) {
  return escapeHtml(value);
}

async function analyzeText() {
  const resume_text = resumeTextEl.value.trim();
  const job_description = jobDescriptionEl.value.trim();

  if (!resume_text || !job_description) {
    throw new Error("Paste both the resume text and the job description.");
  }

  const response = await fetch(`${API_BASE}/analyze-text`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ resume_text, job_description }),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || "Text analysis failed.");
  }

  return response.json();
}

async function analyzePdf() {
  const job_description = jobDescriptionEl.value.trim();
  const file = resumeFileEl.files?.[0];

  if (!job_description) {
    throw new Error("Paste a job description before uploading a PDF.");
  }

  if (!file) {
    throw new Error("Choose a PDF resume file.");
  }

  const formData = new FormData();
  formData.append("job_description", job_description);
  formData.append("resume_file", file);

  const response = await fetch(`${API_BASE}/analyze-pdf`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || "PDF analysis failed.");
  }

  return response.json();
}

modeButtons.forEach((button) => {
  button.addEventListener("click", () => setMode(button.dataset.mode));
});

fillSampleBtn.addEventListener("click", () => {
  jobDescriptionEl.value = sampleJob;
  resumeTextEl.value = sampleResume;
  setMode("text");
  setStatus("Sample data loaded.");
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  setLoading(true);
  setStatus("Running analysis...");

  try {
    const result = activeMode === "pdf" ? await analyzePdf() : await analyzeText();
    renderResults(result);
    setStatus("Analysis complete.");
  } catch (error) {
    renderEmptyState();
    setStatus(error.message || "Something went wrong.", true);
  } finally {
    setLoading(false);
  }
});

renderEmptyState();