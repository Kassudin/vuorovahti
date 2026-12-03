import { useState } from "react";

import { ReassignmentDialog } from "./ReassignmentDialog";

// The portable example replays responses from the same Flask service as the full demo.
export function AallonExample({ data }) {
  const [dialogOpen, setDialogOpen] = useState(false);
  const [shift, setShift] = useState(data.shift);

  function assignReplacement(shiftId, workerId) {
    const result = data.decisions[workerId];
    setShift(result.shift);
    return result;
  }

  return (
    <main className="main">
      <section className="worker-panel">
        <span className="eyebrow">Työnjohtodemo</span>
        <h1>Vuorovahti</h1>
        <p>Valitse työvuoro, jonka sijaisjärjestelyä haluat käsitellä.</p>
        <h2>{shift.site_name}</h2>
        <p>{shift.start}–{shift.end} · {shift.status_label}</p>
        <p>{shift.assigned_worker
          ? `Vahvistettu sijainen: ${shift.assigned_worker.name}`
          : `Poissaolija: ${shift.original_worker.name}`}</p>
        <button className="button button--primary" onClick={() => {
          setShift(data.shift);
          setDialogOpen(true);
        }}>
          {shift.assigned_worker ? "Kokeile toista valintaa" : "Käsittele vuoro"}
        </button>
      </section>
      {dialogOpen && (
        <ReassignmentDialog shift={data.shift} assignReplacement={assignReplacement}
          onChanged={() => {}} onClose={() => setDialogOpen(false)} />
      )}
    </main>
  );
}
