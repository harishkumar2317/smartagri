import { Link } from "react-router-dom";
import { EmptyState } from "../components/States";
import { useI18n } from "../i18n";

export default function NotFound() {
  const { t } = useI18n();
  return (
    <div className="mx-auto max-w-3xl px-4 py-16">
      <EmptyState
        title={t("notFound.title")}
        hint={t("notFound.body")}
        action={
          <Link to="/" className="btn-primary mt-4">
            {t("notFound.backHome")}
          </Link>
        }
      />
    </div>
  );
}
