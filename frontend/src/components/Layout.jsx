import { useState } from "react";
import { Link, NavLink, Outlet } from "react-router-dom";
import { useI18n } from "../i18n";
import { PlantIcon, MenuIcon, XIcon } from "./Icons";
import LanguageSwitcher from "./LanguageSwitcher";

const LINKS = [
  ["/", "nav.home"],
  ["/detect", "nav.detect"],
  ["/library", "nav.library"],
  ["/history", "nav.history"],
  ["/about", "nav.about"],
];

function navClass({ isActive }) {
  return `rounded-lg px-3 py-2 text-sm font-medium transition ${
    isActive ? "bg-brand-100 text-brand-800" : "text-slate-600 hover:bg-brand-50 hover:text-brand-800"
  }`;
}

export default function Layout() {
  const { t } = useI18n();
  const [open, setOpen] = useState(false);

  return (
    <div className="flex min-h-screen flex-col">
      <a
        href="#main"
        className="sr-only rounded-md bg-white px-4 py-2 font-semibold text-brand-800 focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-50"
      >
        {t("common.skipToContent")}
      </a>
      <header className="no-print sticky top-0 z-40 border-b border-brand-100 bg-white/90 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3">
          <Link to="/" className="flex items-center gap-2" onClick={() => setOpen(false)}>
            <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-brand-700 text-white">
              <PlantIcon className="h-5 w-5" />
            </span>
            <span className="text-lg font-bold text-brand-900">{t("appName")}</span>
          </Link>

          <nav className="hidden items-center gap-1 md:flex" aria-label={t("nav.menu")}>
            {LINKS.map(([to, key]) => (
              <NavLink key={to} to={to} end={to === "/"} className={navClass}>
                {t(key)}
              </NavLink>
            ))}
          </nav>

          <div className="flex items-center gap-2">
            <LanguageSwitcher />
            <button
              type="button"
              className="rounded-lg p-2 text-slate-600 hover:bg-brand-50 md:hidden"
              aria-expanded={open}
              aria-controls="mobile-nav"
              aria-label={open ? t("nav.closeMenu") : t("nav.menu")}
              onClick={() => setOpen((value) => !value)}
            >
              {open ? <XIcon /> : <MenuIcon />}
            </button>
          </div>
        </div>

        {open && (
          <nav id="mobile-nav" className="border-t border-brand-100 bg-white px-4 pb-4 md:hidden" aria-label={t("nav.menu")}>
            <div className="flex flex-col gap-1 pt-2">
              {LINKS.map(([to, key]) => (
                <NavLink key={to} to={to} end={to === "/"} className={navClass} onClick={() => setOpen(false)}>
                  {t(key)}
                </NavLink>
              ))}
            </div>
          </nav>
        )}
      </header>

      <main id="main" className="flex-1">
        <Outlet />
      </main>

      <footer className="no-print border-t border-brand-100 bg-white py-6">
        <div className="mx-auto flex max-w-6xl flex-col gap-2 px-4 text-sm text-slate-500 sm:flex-row sm:items-center sm:justify-between">
          <p>Â© {new Date().getFullYear()} SmartAgri · {t("tagline")}</p>
          <p className="max-w-md sm:text-right">{t("footer.disclaimer")}</p>
        </div>
      </footer>
    </div>
  );
}
