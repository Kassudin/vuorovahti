export class ApiClientError extends Error {
  constructor(message, code, details = {}) {
    super(message);
    this.name = "ApiClientError";
    this.code = code;
    this.details = details;
  }
}

async function request(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: {
      ...(options.method === "POST" ? { "X-Demo-Request": "1" } : {}),
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      ...options.headers,
    },
  });

  const payload = await response.json().catch(() => null);
  if (!response.ok) {
    throw new ApiClientError(
      payload?.error?.message || "Palvelimeen ei saatu yhteyttä.",
      payload?.error?.code || "REQUEST_FAILED",
      payload?.error?.details,
    );
  }
  return payload;
}

export const api = {
  startScenario: (absent) => request(`/api/demo/scenarios/${absent}`, { method: "POST" }),
  dashboard: () => request("/api/dashboard"),
  reportAbsence: (shiftId, reason) =>
    request(`/api/shifts/${shiftId}/absence`, {
      method: "POST",
      body: JSON.stringify({ reason }),
    }),
  assignReplacement: (shiftId, workerId) =>
    request(`/api/shifts/${shiftId}/assign`, {
      method: "POST",
      body: JSON.stringify({ worker_id: workerId }),
    }),
  resolve: (shiftId, outcome, workerId) => request(`/api/shifts/${shiftId}/resolve`, {
    method: "POST", body: JSON.stringify({ outcome, worker_id: workerId }),
  }),
  escalate: (shiftId, note) =>
    request(`/api/shifts/${shiftId}/escalate`, {
      method: "POST",
      body: JSON.stringify({ note }),
    }),
  reset: () => request("/api/demo/reset", { method: "POST" }),
};

