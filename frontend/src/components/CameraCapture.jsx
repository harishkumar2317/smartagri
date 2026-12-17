import { useEffect, useRef, useState } from "react";
import { useI18n } from "../i18n";
import { CameraIcon, XIcon } from "./Icons";

/**
 * Live camera capture (getUserMedia) with a graceful fallback message.
 * The still frame is returned as a JPEG File.
 */
export default function CameraCapture({ onCapture, onClose }) {
  const { t } = useI18n();
  const videoRef = useRef(null);
  const [error, setError] = useState("");
  const [ready, setReady] = useState(false);

  useEffect(() => {
    let stream;
    let cancelled = false;

    async function start() {
      if (!navigator.mediaDevices?.getUserMedia) {
        setError(t("detect.cameraError"));
        return;
      }
      try {
        stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" }, audio: false });
        if (cancelled) {
          stream.getTracks().forEach((track) => track.stop());
          return;
        }
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          await videoRef.current.play();
          setReady(true);
        }
      } catch {
        setError(t("detect.cameraError"));
      }
    }

    start();
    return () => {
      cancelled = true;
      stream?.getTracks().forEach((track) => track.stop());
    };
  }, [t]);

  function capture() {
    const video = videoRef.current;
    if (!video || !video.videoWidth) return;
    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext("2d").drawImage(video, 0, 0);
    canvas.toBlob(
      (blob) => {
        if (blob) onCapture(new File([blob], "camera.jpg", { type: "image/jpeg" }));
      },
      "image/jpeg",
      0.9
    );
  }

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-label={t("detect.cameraTitle")}
    >
      <div className="w-full max-w-lg rounded-2xl bg-white p-4 shadow-xl">
        <div className="mb-3 flex items-center justify-between">
          <h2 className="flex items-center gap-2 text-lg font-semibold text-brand-900">
            <CameraIcon /> {t("detect.cameraTitle")}
          </h2>
          <button type="button" onClick={onClose} className="rounded-lg p-2 hover:bg-brand-50" aria-label={t("common.close")}>
            <XIcon />
          </button>
        </div>

        {error ? (
          <p role="alert" className="rounded-xl bg-red-50 p-4 text-sm text-red-700">
            {error}
          </p>
        ) : (
          <video
            ref={videoRef}
            className="aspect-square w-full rounded-xl bg-black object-cover"
            muted
            playsInline
            aria-label={t("detect.cameraTitle")}
          />
        )}

        <div className="mt-4 flex justify-end gap-2">
          <button type="button" className="btn-secondary" onClick={onClose}>
            {t("detect.cancel")}
          </button>
          <button type="button" className="btn-primary" onClick={capture} disabled={!ready || Boolean(error)}>
            <CameraIcon /> {t("detect.capture")}
          </button>
        </div>
      </div>
    </div>
  );
}
