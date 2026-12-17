import { useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { predictImage } from "../api/client";
import CameraCapture from "../components/CameraCapture";
import { CameraIcon, CheckIcon, Spinner, UploadIcon, XIcon } from "../components/Icons";
import { useI18n } from "../i18n";

const ACCEPTED = ["image/jpeg", "image/png", "image/webp"];
const MAX_BYTES = 5 * 1024 * 1024;
const RESULT_KEY = "smartagri.lastResult";

export default function Detect() {
  const { t } = useI18n();
  const navigate = useNavigate();
  const inputRef = useRef(null);
  const cameraInputRef = useRef(null);
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [dragging, setDragging] = useState(false);
  const [cameraOpen, setCameraOpen] = useState(false);

  function acceptFile(candidate) {
    setError("");
    if (!candidate) return;
    if (!ACCEPTED.includes(candidate.type)) {
      setError(t("detect.errorFileType"));
      return;
    }
    if (candidate.size > MAX_BYTES) {
      setError(t("detect.errorFileSize"));
      return;
    }
    setFile(candidate);
    const reader = new FileReader();
    reader.onload = () => setPreview(reader.result);
    reader.readAsDataURL(candidate);
  }

  function onDrop(event) {
    event.preventDefault();
    setDragging(false);
    acceptFile(event.dataTransfer.files?.[0]);
  }

  function onInput(event) {
    acceptFile(event.target.files?.[0]);
    event.target.value = "";
  }

  function reset() {
    setFile(null);
    setPreview(null);
    setError("");
  }

  async function onSubmit(event) {
    event.preventDefault();
    if (!file) {
      setError(t("detect.errorNoFile"));
      return;
    }
    setLoading(true);
    setError("");
    try {
      const prediction = await predictImage(file);
      const payload = { prediction, preview };
      sessionStorage.setItem(RESULT_KEY, JSON.stringify(payload));
      navigate("/result", { state: payload });
    } catch (err) {
      setError(err.message || t("common.error"));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-5xl px-4 py-10">
      <header className="mb-8">
        <h1 className="section-title">{t("detect.title")}</h1>
        <p className="mt-2 max-w-2xl text-slate-600">{t("detect.subtitle")}</p>
      </header>

      <div className="grid gap-6 lg:grid-cols-[1.6fr_1fr] lg:items-start">
        <form onSubmit={onSubmit} className="card" aria-label={t("detect.title")}>
          <div
            onDragOver={(event) => {
              event.preventDefault();
              setDragging(true);
            }}
            onDragLeave={() => setDragging(false)}
            onDrop={onDrop}
            className={`flex flex-col items-center justify-center rounded-2xl border-2 border-dashed px-6 py-10 text-center transition ${
              dragging ? "border-brand-500 bg-brand-50" : "border-brand-200 bg-brand-50/50"
            }`}
          >
            {preview ? (
              <div className="w-full">
                <img
                  src={preview}
                  alt={t("result.uploadedAlt")}
                  className="mx-auto max-h-72 w-auto rounded-xl object-contain shadow-sm"
                />
                <p className="mt-3 truncate text-xs text-slate-500">{file?.name}</p>
                <div className="mt-4 flex flex-wrap justify-center gap-2">
                  <button type="button" className="btn-secondary" onClick={() => inputRef.current?.click()}>
                    <UploadIcon /> {t("detect.browse")}
                  </button>
                  <button type="button" className="btn-secondary" onClick={reset}>
                    <XIcon /> {t("detect.remove")}
                  </button>
                </div>
              </div>
            ) : (
              <>
                <span className="mb-3 flex h-14 w-14 items-center justify-center rounded-full bg-brand-100 text-brand-700">
                  <UploadIcon className="h-7 w-7" />
                </span>
                <p className="text-lg font-semibold text-brand-900">{t("detect.dropTitle")}</p>
                <p className="mt-1 text-sm text-slate-500">{t("detect.dropHint")}</p>
                <div className="mt-5 flex flex-wrap justify-center gap-2">
                  <button type="button" className="btn-primary" onClick={() => inputRef.current?.click()}>
                    <UploadIcon /> {t("detect.browse")}
                  </button>
                  <button type="button" className="btn-secondary" onClick={() => cameraInputRef.current?.click()}>
                    <CameraIcon /> {t("detect.camera")}
                  </button>
                  <button type="button" className="btn-secondary" onClick={() => setCameraOpen(true)}>
                    {t("detect.useCamera")}
                  </button>
                </div>
                <p className="mt-4 text-xs text-slate-400">{t("detect.supported")}</p>
              </>
            )}
          </div>

          <input
            ref={inputRef}
            type="file"
            accept="image/jpeg,image/png,image/webp"
            className="sr-only"
            onChange={onInput}
            aria-label={t("detect.browse")}
          />
          <input
            ref={cameraInputRef}
            type="file"
            accept="image/*"
            capture="environment"
            className="sr-only"
            onChange={onInput}
            aria-label={t("detect.camera")}
          />

          {error && (
            <p role="alert" className="mt-4 rounded-xl bg-red-50 px-4 py-3 text-sm text-red-700">
              {error}
            </p>
          )}

          <div className="mt-6 flex flex-col-reverse items-stretch justify-between gap-3 sm:flex-row sm:items-center">
            <p className="text-xs text-slate-400">{t("detect.privacy")}</p>
            <button type="submit" className="btn-primary shrink-0" disabled={loading || !file}>
              {loading ? (
                <>
                  <Spinner /> {t("detect.analyzing")}
                </>
              ) : (
                t("detect.submit")
              )}
            </button>
          </div>
          {loading && <p className="mt-2 text-xs text-slate-400 sm:text-right">{t("detect.analyzingHint")}</p>}
        </form>

        <aside className="card">
          <h2 className="flex items-center gap-2 text-lg font-bold text-brand-900">
            <CheckIcon className="h-5 w-5 text-brand-600" /> {t("detect.tipsTitle")}
          </h2>
          <ul className="mt-4 space-y-3 text-sm text-slate-600">
            {["detect.tip1", "detect.tip2", "detect.tip3"].map((key) => (
              <li key={key} className="flex gap-2">
                <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-brand-500" aria-hidden="true" />
                {t(key)}
              </li>
            ))}
          </ul>
        </aside>
      </div>

      {cameraOpen && (
        <CameraCapture
          onClose={() => setCameraOpen(false)}
          onCapture={(captured) => {
            acceptFile(captured);
            setCameraOpen(false);
          }}
        />
      )}
    </div>
  );
}
