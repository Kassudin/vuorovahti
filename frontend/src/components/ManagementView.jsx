import { Icon } from "../Icons";
import { ShiftCard } from "./ShiftCard";

export function ManagementView({ dashboard, dateLabel, onOpen }) {
  const pendingShifts = dashboard.shifts.filter((shift) =>
    ["open", "uncovered"].includes(shift.status)
  );

  return (
    <>
      <section className="hero">
        <div>
          <span className="hero__date">
            <Icon name="calendar" size={18} />
            {dateLabel}
          </span>
          <h1>Huomisen vuorot</h1>
          <p>
            Käsittele työntekijöiden poissaoloilmoitukset ja järjestä sijainen.
          </p>
        </div>
        <div className="hero__summary" aria-label="Vuorojen yhteenveto">
          <div>
            <strong>{dashboard.summary.total}</strong>
            <span>vuoroa</span>
          </div>
          <div>
            <strong>{dashboard.summary.covered}</strong>
            <span>korvattu</span>
          </div>
          <div className={dashboard.summary.attention ? "has-attention" : ""}>
            <strong>{dashboard.summary.attention}</strong>
            <span>vaatii huomiota</span>
          </div>
        </div>
      </section>

      <section className="demo-guide" aria-label="Demon kokeiluohje">
        <span className="demo-guide__icon">
          <Icon name="spark" />
        </span>
        <div>
          <strong>Poissaoloilmoitukset</strong>
          {pendingShifts.length === 0 && (
            <p>Ei avoimia ilmoituksia. Aloita uusi kierros Tilanteet-näkymästä.</p>
          )}
          {pendingShifts.map((shift) => (
            <div className="absence-notification" key={shift.id}>
              <p>{shift.original_worker.name} · {shift.site_name} · {shift.start}–{shift.end}</p>
              <button className="button button--card" onClick={() => onOpen(shift)}>Käsittele ilmoitus</button>
            </div>
          ))}
        </div>
      </section>

      <div className="dashboard-grid">
        <section aria-labelledby="shifts-title">
          <div className="section-title">
            <div>
              <span className="eyebrow">Päivän suunnitelma</span>
              <h2 id="shifts-title">Työvuorot</h2>
            </div>
            <span>{dashboard.shifts.length} kohdetta</span>
          </div>
          <div className="shift-grid">
            {dashboard.shifts.map((shift) => (
              <ShiftCard shift={shift} key={shift.id} onOpen={onOpen} />
            ))}
          </div>
        </section>

        <aside className="activity" aria-labelledby="activity-title">
          <div className="section-title section-title--compact">
            <div>
              <span className="eyebrow">Tilannekuva</span>
              <h2 id="activity-title">Tapahtumat</h2>
            </div>

          </div>
          <ol className="timeline">
            {dashboard.events.map((event) => (
              <li key={event.id}>
                <span className={`timeline__dot timeline__dot--${event.kind}`} />
                <time>{event.time}</time>
                <div>
                  <strong>{event.title}</strong>
                  <p>{event.description}</p>
                </div>
              </li>
            ))}
          </ol>
        </aside>
      </div>
    </>
  );
}
