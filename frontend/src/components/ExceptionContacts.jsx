import { useState } from "react";

import { Icon } from "../Icons";

export function ExceptionContacts({ shift }) {
  const [callNotice, setCallNotice] = useState("");
  const noApplicants = shift.applicant_count === 0;

  return (
    <div className="exception-hero exception-hero--focused">
      <span className="exception-hero__icon">
        <Icon name="alert" size={26} />
      </span>
      <div>
        <span className="eyebrow">Poikkeustilanne</span>
        <h3>{noApplicants ? "Vuoroon ei ole hakemuksia" : "Vapaata sijaista ei löytynyt"}</h3>
        {noApplicants ? (
          <>
            <p>Soita työntekijälle ja kysy, voiko hän ottaa vuoron, tai ilmoita asiakkaalle siivouksen siirtymisestä.</p>
            <p><strong>Kuvitteelliset yhteystiedot</strong><br />
              Aino Laine: +358 00 000 0001<br />
              Veera Salmi: +358 00 000 0002<br />
              Niemen koti: niemen.koti@example.invalid
            </p>
            <div className="demo-call-actions">
              {shift.contact_workers.map((worker) => (
                <div className="demo-worker-row" key={worker.id}>
                  <strong>{worker.name}</strong>
                  <span>{worker.has_overlap ? "Päällekkäinen vuoro" : "Ei päällekkäistä vuoroa"}</span>
                  <button className="button button--ghost" type="button"
                    onClick={() => setCallNotice(`Demopuhelu: ${worker.name}. Vuoro odottaa vastausta.`)}>
                    Soita (demo)
                  </button>
                </div>
              ))}
            </div>
            {callNotice && <p role="status">{callNotice}</p>}
          </>
        ) : (
          <>
            {shift.exclusions.map((worker) => (
              <p key={worker.id}><strong>{worker.name}</strong> · {worker.reasons.join(" · ")}</p>
            ))}
            <h4>Vapaat siivoojat:</h4>
            {shift.contact_workers.map((worker) => (
              <div className="demo-worker-row" key={worker.id}>
                <strong>{worker.name}</strong><span>{worker.phone}</span>
              </div>
            ))}
            <h4>Ilmoita kohteelle</h4>
            <p>Sovi asiakkaan kanssa siivousvuoron siirtämisestä.</p>
            <p><strong>Kohteen kuvitteelliset yhteystiedot</strong><br />
              {shift.site_name}<br />
              Puhelin: {shift.site_phone}<br />
              Sähköposti: {shift.site_email}
            </p>
          </>
        )}
      </div>
    </div>
  );
}
