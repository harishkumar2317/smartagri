/**
 * Localisation helpers for backend-provided content.
 *
 * Recommendations are generated in English by the backend. When a translation
 * exists for the predicted class (Tamil/Hindi for the five priority diseases),
 * it replaces the English text; otherwise the backend text is shown.
 */

export function localizeRecommendations(recommendations, classId, i18n) {
  if (!recommendations || !classId) return recommendations;
  const prefix = `recommendations.${classId}`;
  if (!i18n.has(`${prefix}.summary`)) return recommendations;
  return {
    ...recommendations,
    summary: i18n.t(`${prefix}.summary`, recommendations.summary),
    immediate_actions: i18n.tm(`${prefix}.immediate_actions`) ?? recommendations.immediate_actions,
    preventive_measures: i18n.tm(`${prefix}.preventive_measures`) ?? recommendations.preventive_measures,
    long_term_practices: i18n.tm(`${prefix}.long_term_practices`) ?? recommendations.long_term_practices,
  };
}

export function localizeDiseaseName(classId, fallback, i18n) {
  if (!classId) return fallback;
  return i18n.t(`diseases.${classId}.name`, fallback);
}
