import { useEffect, useRef, useState } from "react";

import { api } from "../api";
import { ExceptionContacts } from "./ExceptionContacts";
import { Icon } from "../Icons";

function Workload({ person }) {
  const hours = (minutes) => (minutes / 60).toLocaleString("fi-FI", { maximumFractionDigits: 2 });
  return (
    <span className="workload">
      <span>Tehty tällä viikolla {hours(person.worked_minutes)} h</span>
      <span>
        Vuoron jälkeen {hours(person.projected_minutes)} h
        {person.overtime_minutes > 0 && (
          <strong className="overtime-warning"> · {hours(person.overtime_minutes)} h yli sopimustuntien</strong>
        )}
      </span>
      <span>Päällekkäinen vuoro: {person.has_overlap ? "kyllä" : "ei"}</span>
    </span>
  );
}

function UnavailableWorkers({ people }) {
  return people.map((person) => (
    <div className="near-miss" key={person.id}>
      <span className="avatar avatar--small">{person.initials}</span>
      <div>
        <strong>{person.name}</strong>
        <Workload person={person} />
        <p>{person.reasons.join(" · ")}</p>
      </div>
    </div>
  ));
}

export function ReassignmentDialog({ shift, onClose, onChanged, assignReplacement = api.assignReplacement }) {
  const dialogRef = useRef(null);
  const { candidates, exclusions } = shift;
  const [selectedWorker, setSelectedWorker] = useState(candidates[0]?.id || "");
  const [choosingOutcome, setChoosingOutcome] = useState(false);
  const [contactId, setContactId] = useState("");
  const [outcome, setOutcome] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [resultMessage, setResultMessage] = useState("");

  const needsReplacement = shift.status === "open";
  const selectedCandidate = candidates.find((candidate) => candidate.id === selectedWorker);
  const confirmLabel = selectedCandidate?.overtime_minutes > 0
    ? "Vahvista sijainen yli sopimustuntien"
    : "Vahvista sijainen";

  useEffect(() => {
    const dialog = dialogRef.current;
    if (dialog && !dialog.open) dialog.showModal();
    return () => {
      if (dialog?.open) dialog.close();
    };
  }, []);

  const unavailableWorkers = [...exclusions]
    .sort((a, b) => a.reasons.length - b.reasons.length || a.name.localeCompare(b.name, "fi"))
    .slice(0, 3);

  async function submitDecision(event) {
    event.preventDefault();
    if (!needsReplacement && !choosingOutcome) {
      setChoosingOutcome(true);
      return;
    }
    setBusy(true);
    setError("");
    try {
      const result = needsReplacement
        ? await assignReplacement(shift.id, selectedWorker)
        : await api.resolve(shift.id, outcome, outcome === "replacement_found" ? contactId : undefined);
      setResultMessage(result.message);
      await onChanged();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setBusy(false);
    }
  }

  function requestClose() {
    if (!busy) onClose();
  }

  return (
    <dialog
      className="dialog"
      ref={dialogRef}
      onCancel={(event) => {
        event.preventDefault();
        requestClose();
      }}
      onClose={requestClose}
      aria-labelledby="dialog-title"
    >
      <div className="dialog__bar">
        <div>
          <span className="eyebrow">{shift.start}–{shift.end}</span>
          <h2 id="dialog-title">{shift.site_name}</h2>
        </div>
        <button className="icon-button" type="button" onClick={requestClose} aria-label="Sulje">
          <Icon name="close" />
        </button>
      </div>

      <div className="stepper" aria-label="Työnkulun vaiheet">
        <span className="is-done">1. Poissaolo</span>
        <span className={resultMessage ? "is-done" : "is-active"}>2. Ratkaisu</span>
        <span className={resultMessage ? "is-active" : ""}>3. Valmis</span>
      </div>

      {error && (
        <div className="error-box" role="alert">
          <Icon name="alert" size={19} />
          {error}
        </div>
      )}

      {!resultMessage && needsReplacement && (
        <form onSubmit={submitDecision}>
          <div className="dialog__content">
            <div className="section-heading">
              <div>
                <span className="eyebrow">Poissaolija · {shift.original_worker.name}</span>
                <h3>Vuoroon halukkaat työntekijät</h3>
              </div>
              <span className="count-badge">{candidates.length} löytyi</span>
            </div>
            <div className="candidate-list">
              {candidates.map((candidate) => (
                <label
                  className={`candidate ${selectedWorker === candidate.id ? "is-selected" : ""}`}
                  key={candidate.id}
                >
                  <input
                    type="radio"
                    name="candidate"
                    value={candidate.id}
                    checked={selectedWorker === candidate.id}
                    onChange={() => setSelectedWorker(candidate.id)}
                  />
                  <span className="avatar">{candidate.initials}</span>
                  <span className="candidate__main">
                    <strong>{candidate.name}</strong>
                    <Workload person={candidate} />
                  </span>
                </label>
              ))}
            </div>
            <p className="explanation">
              Viikkoarvio sisältää tehdyt tunnit, muut suunnitellut vuorot ja tämän vuoron. Kuvitteellisten työsopimusten mukaan siivoustyötä tehdään 40 h viikossa.
            </p>
            {unavailableWorkers.length > 0 && (
              <details className="unavailable-workers" open>
                <summary>Hakijat, joita ei voi valita</summary>
                <UnavailableWorkers people={unavailableWorkers} />
              </details>
            )}
          </div>
          <div className="dialog__actions">
            <button className="button button--ghost" type="button" onClick={requestClose}>
              Jätä kesken
            </button>
            <button
              className="button button--primary"
              type="submit"
              disabled={busy || !selectedWorker}
            >
              {busy ? "Vahvistetaan…" : confirmLabel}
            </button>
          </div>
        </form>
      )}

      {!resultMessage && !needsReplacement && (
        <form onSubmit={submitDecision}>
          <div className="dialog__content">
            {choosingOutcome ? (
              <fieldset className="resolution-options">
                <legend>Miten tilanne ratkesi?</legend>
                {[["rescheduled", "Vuoro siirretty toiselle päivälle"], ["replacement_found", "Sijainen löydetty"]].map(([value, label]) => (
                  <label key={value}>
                    <input type="radio" name="outcome" value={value} required
                      checked={outcome === value} onChange={() => setOutcome(value)} /> {label}
                  </label>
                ))}
                {outcome === "replacement_found" && (
                  <label>Valitse sijainen
                    <select required value={contactId} onChange={(event) => setContactId(event.target.value)}>
                      <option value="">Valitse henkilö</option>
                      {shift.contact_workers.filter((worker) => !worker.reasons.length).map((worker) => (
                        <option key={worker.id} value={worker.id}>{worker.name}</option>
                      ))}
                    </select>
                  </label>
                )}
              </fieldset>
            ) : <ExceptionContacts shift={shift} />}
          </div>
          <div className="dialog__actions">
            <button className="button button--ghost" type="button" onClick={requestClose}>
              Jätä kesken
            </button>
            <button className="button button--resolve" type="submit" disabled={busy || (choosingOutcome && !outcome) || (outcome === "replacement_found" && !contactId)}>
              {busy ? "Tallennetaan…" : choosingOutcome ? "Tallenna ratkaisu" : "Merkitse selvitetyksi"}
            </button>
          </div>
        </form>
      )}

      {resultMessage && (
        <div className="result-view">
          <span className={`result-view__icon result-view__icon--${needsReplacement ? "success" : "resolved"}`}>
            <Icon name="check" size={38} />
          </span>
          <span className="eyebrow">Työnkulku valmis</span>
          <h3>{!needsReplacement ? "Tilanne selvitetty" : "Vuoro on jälleen katettu"}</h3>
          <p>{resultMessage}</p>
          <button className="button button--primary" type="button" onClick={requestClose}>
            Palaa vuoroihin
          </button>
        </div>
      )}
    </dialog>
  );
}
