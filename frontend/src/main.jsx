import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import { AallonExample } from "./components/AallonExample";
import App from "./App";
import "./styles.css";

const example = document.getElementById("aallon-esimerkki");

createRoot(document.getElementById("root")).render(
  <StrictMode>
    {example ? <AallonExample data={JSON.parse(example.textContent)} /> : <App />}
  </StrictMode>,
);

