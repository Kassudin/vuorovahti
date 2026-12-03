import { useCallback, useEffect, useState } from "react";

import { api } from "./api";
import { Icon } from "./Icons";
import { ReassignmentDialog } from "./components/ReassignmentDialog";
import { ManagementView } from "./components/ManagementView";

function formatDate(date) {
  const formatted = new Intl.DateTimeFormat("fi-FI", {
    weekday: "long",
    day: "numeric",
    month: "long",
    year: "numeric",
  }).format(new Date(`${date}T12:00:00`));
  return formatted.charAt(0).toUpperCase() + formatted.slice(1);
}

function LoadingView() {
  return (
    <div className="loading-view" role="status">
      <span className="loading-view__mark">V</span>
      <p>Ladataan demopäivää…</p>
    </div>
  );
}

export default function App() {
  const [dashboard, setDashboard] = useState(null);
  const [selectedShift, setSelectedShift] = useState(null);
  const [error, setError] = useState("");
  const [toast, setToast] = useState("");
  const [view, setView] = useState("scenarios");
  const [reporting, setReporting] = useState(false);

  async function startScenario(absent) {
    setReporting(true);
    setError("");
    try {
      const data = await api.startScenario(absent);
      setDashboard(data);
      setView("management");
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setReporting(false);
    }
  }

  const loadDashboard = useCallback(async () => {
    const data = await api.dashboard();
    setDashboard(data);
    return data;
  }, []);

  useEffect(() => {
    loadDashboard().catch((requestError) => setError(requestError.message));
  }, [loadDashboard]);

  useEffect(() => {
    if (view !== "management" || selectedShift) return;
    const refresh = () => loadDashboard().catch(() => {});
    refresh();
    const interval = window.setInterval(refresh, 3000);
    return () => window.clearInterval(interval);
  }, [view, selectedShift, loadDashboard]);

  useEffect(() => {
    if (!toast) return undefined;
    const timeout = window.setTimeout(() => setToast(""), 3200);
    return () => window.clearTimeout(timeout);
  }, [toast]);

  if (!dashboard && !error) return <LoadingView />;

  if (!dashboard) {
    return (
      <main className="fatal-error">
        <Icon name="alert" size={32} />
        <h1>Demoa ei voitu ladata</h1>
        <p>{error}</p>
        <button className="button button--primary" type="button" onClick={() => window.location.reload()}>
          Yritä uudelleen
        </button>
      </main>
    );
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="#main" aria-label="Vuorovahti, siirry sisältöön">
          <span className="brand__mark">V</span>
          <span>
            <strong>Vuorovahti</strong>
            <small>Työnjohtodemo</small>
          </span>
        </a>
        <nav className="view-switch" aria-label="Valitse demon näkymä">
          <button className="button" aria-pressed={view === "scenarios"} onClick={() => setView("scenarios")}>Tilanteet</button>
          <button className="button" disabled={!dashboard.shifts.some((shift) => shift.original_worker) && dashboard.events.length === 1} aria-pressed={view === "management"} onClick={() => setView("management")}>Työnjohto</button>
        </nav>
      </header>

      <main id="main" className={view === "scenarios" ? "main main--scenarios" : "main"}>
        {error && <div className="page-error" role="alert">{error}</div>}
        {view === "scenarios" ? (
          <section className="worker-panel">
            <h1>Valitse tilanne</h1>
            <p>Kumpikin tilanne aloittaa uuden demokierroksen.</p>
            <article>
              <h2>Sara ei pääse töihin</h2>
              <p>Tomi ja Aino ovat ilmoittautuneet Saran vuoroon. Valitse vuoroon sijainen.</p>
              <button className="button button--primary" disabled={reporting} onClick={() => startScenario("sara")}>Käsittele Saran poissaolo</button>
            </article>
            <article>
              <h2>Tomi ei pääse töihin</h2>
              <p>Ainolla ja Saralla on päällekkäiset vuorot. Kysy vapaata siivoojaa tai sovi kohteen kanssa siirrosta.</p>
              <button className="button button--primary" disabled={reporting} onClick={() => startScenario("tomi")}>Käsittele Tomin poissaolo</button>
            </article>
          </section>
        ) : (
          <ManagementView dashboard={dashboard} dateLabel={formatDate(dashboard.demo.date)} onOpen={setSelectedShift} />
        )}
      </main>

      <footer>
        <p>{dashboard.demo.label} · Kaikki nimet, kohteet ja tapahtumat ovat keksittyjä.</p>
      </footer>

      {selectedShift && (
        <ReassignmentDialog
          shift={selectedShift}
          onClose={() => setSelectedShift(null)}
          onChanged={async () => {
            await loadDashboard();
            setToast("Tilannekuva päivitettiin.");
          }}
        />
      )}

      {toast && (
        <div className="toast" role="status">
          <Icon name="check" size={19} />
          {toast}
        </div>
      )}
    </div>
  );
}
