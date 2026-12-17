import { describe, expect, it } from "vitest";
import hi from "../i18n/hi.json";
import en from "../i18n/en.json";
import ta from "../i18n/ta.json";
import { lookup } from "../i18n";
import { localizeDiseaseName, localizeRecommendations } from "../i18n/localize";

const PRIORITY_IDS = [
  "tomato_early_blight",
  "tomato_late_blight",
  "potato_early_blight",
  "potato_late_blight",
  "corn_common_rust",
];

const baseRecommendations = {
  summary: "English summary",
  immediate_actions: ["English immediate"],
  preventive_measures: ["English preventive"],
  long_term_practices: ["English long-term"],
  consult_officer_when: ["English consult"],
};

describe("translation resources", () => {
  it("resolves nested keys", () => {
    expect(lookup(en, "nav.home")).toBe("Home");
    expect(lookup(en, "missing.key")).toBeUndefined();
  });

  it("has Tamil and Hindi recommendation text for the five priority diseases", () => {
    for (const id of PRIORITY_IDS) {
      expect(ta.recommendations[id]?.summary, `ta ${id}`).toBeTruthy();
      expect(hi.recommendations[id]?.summary, `hi ${id}`).toBeTruthy();
      expect(ta.recommendations[id]?.immediate_actions?.length, `ta ${id} actions`).toBeGreaterThan(0);
      expect(hi.recommendations[id]?.immediate_actions?.length, `hi ${id} actions`).toBeGreaterThan(0);
    }
  });

  it("keeps the core UI labels translated", () => {
    expect(ta.nav.detect).not.toBe(en.nav.detect);
    expect(hi.nav.detect).not.toBe(en.nav.detect);
  });
});

describe("localizeRecommendations", () => {
  const i18n = {
    has: (key) => key === "recommendations.tomato_early_blight.summary",
    t: (key, fallback) => (key === "recommendations.tomato_early_blight.summary" ? "Tamil summary" : fallback),
    tm: (key) => (key === "recommendations.tomato_early_blight.immediate_actions" ? ["Tamil action"] : null),
  };

  it("replaces available fields and falls back per field", () => {
    const localized = localizeRecommendations(baseRecommendations, "tomato_early_blight", i18n);
    expect(localized.summary).toBe("Tamil summary");
    expect(localized.immediate_actions).toEqual(["Tamil action"]);
    expect(localized.preventive_measures).toEqual(["English preventive"]);
    expect(localized.consult_officer_when).toEqual(["English consult"]);
  });

  it("returns the original recommendations for untranslated classes", () => {
    const localized = localizeRecommendations(baseRecommendations, "apple_apple_scab", i18n);
    expect(localized).toBe(baseRecommendations);
  });

  it("localizes known disease names and falls back otherwise", () => {
    const nameI18n = {
      t: (key, fallback) => (key === "diseases.tomato_early_blight.name" ? "டமாட்டோ" : fallback),
    };
    expect(localizeDiseaseName("tomato_early_blight", "Early blight", nameI18n)).toBe("டமாட்டோ");
    expect(localizeDiseaseName("grape_black_rot", "Black rot", nameI18n)).toBe("Black rot");
  });
});
