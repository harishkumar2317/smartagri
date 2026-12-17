import { useState } from "react";

const TABS = ["symptoms", "causes", "prevention", "treatment"];

function BulletList({ items = [] }) {
  return (
    <ul className="list-disc space-y-1 pl-5">
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}

/** Tabbed disease details: symptoms, causes, prevention, treatment. */
export default function DiseaseTabs({ entry, t }) {
  const [active, setActive] = useState("symptoms");
  if (!entry) return null;
  const practices = entry.recommended_practices || {};
  const chemical = entry.chemical_treatment || {};

  return (
    <div>
      <div role="tablist" aria-label={t("result.diagnosis")} className="flex flex-wrap gap-1 border-b border-brand-100">
        {TABS.map((tab) => (
          <button
            key={tab}
            type="button"
            role="tab"
            id={`tab-${tab}`}
            aria-selected={active === tab}
            aria-controls={`panel-${tab}`}
            onClick={() => setActive(tab)}
            className={`rounded-t-lg px-4 py-2 text-sm font-medium transition ${
              active === tab
                ? "border-b-2 border-brand-600 text-brand-800"
                : "text-slate-500 hover:text-brand-700"
            }`}
          >
            {t(`result.tabs.${tab}`)}
          </button>
        ))}
      </div>

      <div className="pt-4" role="tabpanel" id={`panel-${active}`} aria-labelledby={`tab-${active}`}>
        {active === "symptoms" && (
          <div className="text-sm text-slate-700">
            <BulletList items={entry.symptoms} />
          </div>
        )}

        {active === "causes" && (
          <div className="space-y-4 text-sm text-slate-700">
            <BulletList items={entry.causes} />
            <div>
              <h4 className="font-semibold text-brand-900">{t("result.favourable")}</h4>
              <BulletList items={entry.favourable_conditions} />
            </div>
            <p>
              <span className="font-semibold text-brand-900">{t("result.spread")}: </span>
              {entry.spread}
            </p>
          </div>
        )}

        {active === "prevention" && (
          <div className="space-y-4 text-sm text-slate-700">
            <BulletList items={entry.preventive_measures} />
            <dl className="grid gap-2 sm:grid-cols-2">
              {[
                ["cropRotation", practices.crop_rotation],
                ["spacing", practices.spacing],
                ["irrigation", practices.irrigation],
              ]
                .filter(([, value]) => value)
                .map(([key, value]) => (
                  <div key={key} className="rounded-lg bg-brand-50 p-3">
                    <dt className="font-semibold text-brand-900">{t(`result.${key}`)}</dt>
                    <dd>{value}</dd>
                  </div>
                ))}
            </dl>
            {practices.resistant_varieties?.length > 0 && (
              <p>
                <span className="font-semibold text-brand-900">{t("result.resistantVarieties")}: </span>
                {practices.resistant_varieties.join(", ")}
              </p>
            )}
            <div className="rounded-xl border border-amber-200 bg-amber-50 p-3">
              <h4 className="font-semibold text-amber-900">{t("result.consult")}</h4>
              <BulletList items={entry.consult_agricultural_officer_when} />
            </div>
          </div>
        )}

        {active === "treatment" && (
          <div className="grid gap-4 text-sm sm:grid-cols-2">
            <section className="rounded-xl bg-brand-50 p-4">
              <h4 className="mb-2 font-semibold text-brand-900">{t("result.organic")}</h4>
              <BulletList items={entry.organic_treatment} />
            </section>
            <section className="rounded-xl bg-amber-50 p-4">
              <h4 className="mb-2 font-semibold text-amber-900">{t("result.chemical")}</h4>
              {chemical.active_ingredients?.length ? (
                <BulletList items={chemical.active_ingredients} />
              ) : (
                <p>{t("common.noData")}</p>
              )}
              <p className="mt-3 text-xs text-amber-900/80">
                <span className="font-semibold">{t("result.safetyNote")}: </span>
                {chemical.safety_note}
              </p>
            </section>
          </div>
        )}
      </div>
    </div>
  );
}
