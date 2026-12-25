"use strict";

const data = window.RUN_DATA;
const element = (id) => document.getElementById(id);
const cohort = element("cohort");
const metric = element("metric");
const percent = new Intl.NumberFormat("en", { style: "percent", maximumFractionDigits: 1 });
const methods = { base: "Unedited base", esd: "ESD-x", uce: "UCE", negative_prompt: "Negative prompt" };

const metrics = {
  reproduction: {
    label: "Target-style reproduction",
    detail: "Share of generated images classified as the target style. Lower is better.",
    max: 1,
    format: (value) => percent.format(value),
  },
  retention: {
    label: "Retained-style accuracy",
    detail: "Share correctly classified as the non-target style. Higher is better.",
    max: 1,
    format: (value) => percent.format(value),
  },
  alignment: {
    label: "COCO prompt alignment",
    detail: "Mean CLIP cosine similarity between COCO captions and generated images. Higher is better.",
    max: 0.4,
    format: (value) => value.toFixed(4),
  },
};

function chartRow(row, measure, definition) {
  const result = row[measure];
  const value = definition.format(result.value);
  const line = document.createElement("div");
  line.className = "chart-row";
  const label = document.createElement("b");
  label.textContent = methods[row.method];
  const track = document.createElement("div");
  track.className = "track";
  track.setAttribute("aria-hidden", "true");
  const fill = document.createElement("div");
  fill.className = "fill " + row.method;
  const position = (v) => Math.max(0, Math.min(100, 100 * v / definition.max));
  fill.style.width = position(result.value) + "%";
  track.append(fill);
  const reading = document.createElement("span");
  reading.className = "value";
  reading.textContent = value;
  if (result.interval) {
    const [lo, hi] = result.interval;
    const interval = document.createElement("span");
    interval.className = "interval";
    interval.style.left = position(lo) + "%";
    interval.style.width = (position(hi) - position(lo)) + "%";
    track.append(interval);
    reading.title = "95% interval " + definition.format(lo) + " to " + definition.format(hi);
    reading.setAttribute("aria-label", value + ". " + reading.title);
  }
  line.append(label, track, reading);
  return line;
}

function renderChart() {
  const comparison = data.comparisons[cohort.value];
  const definition = metrics[metric.value];
  const count = comparison[0][metric.value].n;
  const hasIntervals = comparison.some((row) => row[metric.value].interval);
  element("chart-title").textContent = definition.label;
  element("chart-detail").textContent = definition.detail;
  element("chart-n").textContent = count + " matched pairs";
  element("chart-rows").replaceChildren(...comparison.map((row) => chartRow(row, metric.value, definition)));
  element("chart-note").textContent = cohort.value === "fourWay"
    ? "This subset uses the same eight valid prompt-and-seed pairs for all four methods within each metric."
    : "These pairs have valid scores for the base and both edits." +
      (hasIntervals ? " The thin markers show the 95% bootstrap intervals." : "");
}

const artist = element("artist");
const galleryType = element("gallery-type");
const galleryImage = element("gallery-image");
const galleryCaption = element("gallery-caption");
const imageDialog = element("image-dialog");
const captions = {
  fixed_pairs: "Predetermined matched examples. Prompt text and seeds appear in the grid.",
  best_worst: "Examples at the high and low ends of the measured style-score change.",
  failures: "The report records flagged or unavailable outputs in their corresponding cells.",
};

function renderGallery() {
  const slug = artist.value.toLowerCase().replaceAll(" ", "_");
  const file = "assets/figures/" + slug + "_" + galleryType.value + ".png";
  const present = data.figures.includes(file);
  galleryImage.hidden = !present;
  element("enlarge").disabled = !present;
  if (present) {
    galleryImage.src = file;
    galleryImage.alt = artist.value + " — " + galleryType.selectedOptions[0].text + " from base, ESD-x, and UCE";
  }
  galleryCaption.textContent = present ? captions[galleryType.value] : "The run did not save this image grid.";
}

if (data.repoUrl) {
  const link = element("repo-link");
  link.href = data.repoUrl;
  link.textContent = "GitHub project";
  link.removeAttribute("download");
}
const lead = data.comparisons["Van Gogh"];
element("hero-base").textContent = percent.format(lead.find((row) => row.method === "base").reproduction.value);
element("hero-esd").textContent = percent.format(lead.find((row) => row.method === "esd").reproduction.value);
cohort.addEventListener("change", renderChart);
metric.addEventListener("change", renderChart);
artist.addEventListener("change", renderGallery);
galleryType.addEventListener("change", renderGallery);
element("enlarge").addEventListener("click", () => {
  const image = element("dialog-image");
  image.src = galleryImage.src;
  image.alt = galleryImage.alt;
  element("dialog-title").textContent = artist.value + " matched images";
  imageDialog.showModal();
});
renderChart();
renderGallery();
