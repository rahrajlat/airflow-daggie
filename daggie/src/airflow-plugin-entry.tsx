// src/airflow-plugin-entry.ts
import App from "./App";

// This is the actual widget Airflow renders
export function AirLabsPetWidget() {
  return <App />;
}

// Expose it globally so Airflow can find it
(globalThis as any)["Air Labs Pet Widget"] = AirLabsPetWidget;
(globalThis as any).AirflowPlugin = AirLabsPetWidget;
