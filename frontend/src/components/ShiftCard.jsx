import { Icon } from "../Icons";

const actionLabels = {
  open: "Jatka sijaisen valintaan",
  uncovered: "Ratkaise poikkeus",
};

export function ShiftCard({ shift, onOpen }) {
  const worker = shift.assigned_worker || shift.original_worker;
  const actionLabel = actionLabels[shift.status];

  return (
    <article className={`shift-card shift-card--${shift.status}`}>
      <div className="shift-card__topline">
        <span className={`status status--${shift.status}`}>
          <span className="status__dot" />
          {shift.status_label}
        </span>
        <span className="shift-card__time">
          <Icon name="clock" size={17} />
          {shift.start}–{shift.end}
        </span>
      </div>

      <div className="shift-card__heading">
        <div>
          <h3>{shift.site_name}</h3>
          <p>
            <Icon name="map" size={17} />
            {shift.address}
          </p>
        </div>
      </div>

      <div className="shift-card__person">
        <span className={`avatar ${!shift.assigned_worker ? "avatar--muted" : ""}`}>
          {worker?.initials || "?"}
        </span>
        <div>
          <span className="eyebrow">
            {shift.status === "covered"
              ? "Vahvistettu sijainen"
              : shift.assigned_worker
                ? "Vastuuhenkilö"
                : "Poissaoleva"}
          </span>
          <strong>{worker?.name || "Ei tekijää"}</strong>
        </div>
      </div>

      {shift.status === "escalated" && (
        <div className="inline-note inline-note--warning">
          <Icon name="alert" size={18} />
          <span>{shift.escalation_note}</span>
        </div>
      )}

      {shift.status === "covered" && (
        <div className="inline-note inline-note--success">
          <Icon name="check" size={18} />
          <span>Vuoro on katettu ja valmis.</span>
        </div>
      )}

      {actionLabel && (
        <button className="button button--card" type="button" onClick={() => onOpen(shift)}>
          {actionLabel}
          <Icon name="arrow" size={18} />
        </button>
      )}
    </article>
  );
}
