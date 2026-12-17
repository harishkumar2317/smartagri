/** Printable PDF report (uses the browser's print-to-PDF). */

function esc(value) {
  return String(value ?? "").replace(
    /[&<>"']/g,
    (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[char]
  );
}

function list(items) {
  const entries = (items || []).filter(Boolean);
  if (!entries.length) return "";
  return `<ul>${entries.map((item) => `<li>${esc(item)}</li>`).join("")}</ul>`;
}

/**
 * Open a print-ready report window. Returns false when a popup blocker stops it.
 *
 * @param {object} payload
 * @param {object} payload.prediction API prediction response
 * @param {string|null} payload.preview data URL of the uploaded photo
 * @param {object} payload.recommendations possibly localised recommendations
 * @param {string} payload.diseaseName localised disease name
 */
export function openPrintableReport({ prediction, preview, recommendations, diseaseName }) {
  const win = window.open("", "_blank");
  if (!win) return false;

  const info = prediction.disease_info;
  const severity = prediction.severity || {};
  const top3 = (prediction.top3 || [])
    .map(
      (item, index) =>
        `<tr><td>#${index + 1}</td><td>${esc(item.crop)} - ${esc(item.disease)}</td><td>${Math.round(
          item.confidence * 100
        )}%</td></tr>`
    )
    .join("");

  const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>SmartAgri report - ${esc(prediction.crop)} ${esc(diseaseName)}</title>
<style>
  * { box-sizing: border-box; }
  body { font-family: "Segoe UI", Arial, sans-serif; color: #1f2937; margin: 32px; line-height: 1.5; }
  header { border-bottom: 3px solid #2c6b32; padding-bottom: 12px; margin-bottom: 20px; display: flex; justify-content: space-between; gap: 16px; }
  h1 { color: #1b3920; font-size: 22px; margin: 0; }
  h2 { color: #25562a; font-size: 15px; margin: 22px 0 6px; text-transform: uppercase; letter-spacing: .04em; }
  .meta { color: #6b7280; font-size: 12px; }
  .grid { display: grid; grid-template-columns: 180px 1fr; gap: 20px; align-items: start; }
  .photo { width: 180px; height: 180px; object-fit: cover; border-radius: 12px; border: 1px solid #ddeedd; }
  .kv { width: 100%; border-collapse: collapse; font-size: 13px; }
  .kv td { padding: 4px 8px; border-bottom: 1px solid #eef4ee; }
  .kv td:first-child { color: #6b7280; width: 150px; }
  .badge { display: inline-block; background: #ddeedd; color: #1b3920; border-radius: 999px; padding: 2px 10px; font-size: 12px; font-weight: 600; }
  ul { margin: 4px 0; padding-left: 20px; font-size: 13px; }
  li { margin: 2px 0; }
  table.predictions { border-collapse: collapse; width: 100%; font-size: 13px; }
  table.predictions td { padding: 4px 8px; border-bottom: 1px solid #eef4ee; }
  .note { background: #fffbeb; border: 1px solid #fde68a; border-radius: 8px; padding: 10px; font-size: 12px; color: #78350f; }
  footer { margin-top: 28px; border-top: 1px solid #e5e7eb; padding-top: 10px; font-size: 11px; color: #6b7280; }
  @media print { body { margin: 12mm; } }
</style>
</head>
<body>
<header>
  <div>
    <h1>SmartAgri - Crop Disease Report</h1>
    <div class="meta">Generated ${esc(new Date().toLocaleString())} · Record #${esc(prediction.id)}</div>
  </div>
  <div class="meta">AI-assisted diagnosis<br/>Confirm before chemical use</div>
</header>

<div class="grid">
  ${preview ? `<img class="photo" src="${preview}" alt="Uploaded leaf" />` : `<div class="photo"></div>`}
  <div>
    <table class="kv">
      <tr><td>Crop</td><td><strong>${esc(prediction.crop)}</strong></td></tr>
      <tr><td>Disease</td><td><strong>${esc(diseaseName)}</strong></td></tr>
      <tr><td>Confidence</td><td>${Math.round(prediction.confidence * 100)}% (threshold ${Math.round(prediction.threshold * 100)}%)</td></tr>
      <tr><td>Severity</td><td><span class="badge">${esc(severity.level)}</span> score ${esc(severity.score)}</td></tr>
      <tr><td>Affected leaf area</td><td>${Math.round((severity.affected_area_ratio || 0) * 100)}%</td></tr>
      ${info ? `<tr><td>Pathogen</td><td>${esc(info.pathogen)}</td></tr><tr><td>Type</td><td>${esc(info.type)}</td></tr>` : ""}
    </table>
  </div>
</div>

${prediction.uncertain ? `<p class="note"><strong>Low confidence.</strong> The model could not identify the disease reliably. Retake the photo in better light and do not treat based on this report.</p>` : ""}

<h2>Top 3 predictions</h2>
<table class="predictions">${top3}</table>

<h2>Recommended actions</h2>
<p>${esc(recommendations.summary)}</p>
<h2>Immediate actions</h2>
${list(recommendations.immediate_actions)}
<h2>Preventive measures</h2>
${list(recommendations.preventive_measures)}
<h2>Long-term practices</h2>
${list(recommendations.long_term_practices)}

${
  info
    ? `<h2>Symptoms</h2>${list(info.symptoms)}
       <h2>Favourable conditions</h2>${list(info.favourable_conditions)}
       <h2>Organic treatment</h2>${list(info.organic_treatment)}
       <h2>Chemical treatment (generic active ingredients)</h2>${list(info.chemical_treatment?.active_ingredients)}
       <p class="note">${esc(info.chemical_treatment?.safety_note)}</p>`
    : ""
}

<h2>When to consult an agricultural officer</h2>
${list(recommendations.consult_officer_when)}

<footer>
  Generated by SmartAgri. This report is decision support, not a laboratory diagnosis.
  Always read and follow pesticide labels and local regulations.
</footer>
</body>
</html>`;

  win.document.open();
  win.document.write(html);
  win.document.close();
  win.focus();
  setTimeout(() => win.print(), 350);
  return true;
}
