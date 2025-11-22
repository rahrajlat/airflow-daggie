import DagStateCounts from "./components/DaagieDagQuality";

// Optional runtime shim if something still touches `process`
if (typeof (globalThis as any).process === "undefined") {
  (globalThis as any).process = { env: { NODE_ENV: "production" } };
}

function DagaachuWidget() {
  return <DagStateCounts />;
}

(globalThis as any)["Dagaachu Widget"] = DagaachuWidget;
(globalThis as any).AirflowPlugin = DagaachuWidget;

export default DagaachuWidget;
