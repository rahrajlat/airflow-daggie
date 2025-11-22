import { useState, useEffect } from "react";
import { Box, Typography, Chip } from "@mui/material";

import Daggie from "./Daggie"; // ← your new programmatic character
// -------------------------
// Extract DAG ID from URL
// -------------------------
function getDagIdFromUrl(): string | null {
  const parts = window.location.pathname.split("/").filter(Boolean);
  // Expected: ["dags", "<dag_id>", "plugin", "simple-react-app"]
  const dagsIndex = parts.indexOf("dags");

  if (dagsIndex !== -1 && parts.length > dagsIndex + 1) {
    return decodeURIComponent(parts[dagsIndex + 1]);
  }
  return null;
}

// -------------------------
// Fetch score from backend
// -------------------------
async function getDagDetails(dag_id: string) {
  const response = await fetch(
    `/api/daggie-score/score?dag_id=${encodeURIComponent(dag_id)}`
  );
  const data = await response.json();
  return data["result"];
}

// -------------------------
// Airflow-style info row
// -------------------------
function InfoRow({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <Box
      sx={{
        display: "flex",
        borderTop: "1px solid #2B2F3A",
        "&:first-of-type": { borderTop: "none" },
      }}
    >
      <Box
        sx={{
          flexBasis: "25%",
          flexShrink: 0,
          padding: "8px 12px",
          fontWeight: 500,
          color: "#E8E9EA",
          backgroundColor: "#12141C",
        }}
      >
        {label}
      </Box>
      <Box
        sx={{
          flexGrow: 1,
          padding: "8px 12px",
          backgroundColor: "#161922",
          color: "#E8E9EA",
        }}
      >
        {value}
      </Box>
    </Box>
  );
}

// -------------------------
// Main component
// -------------------------
export default function DagScoreViewer() {
  const [dagScore, setDagScore] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const dagId = getDagIdFromUrl();

    if (!dagId) {
      setError("Could not determine DAG ID from URL");
      return;
    }

    getDagDetails(dagId)
      .then((result) => setDagScore(result))
      .catch((err) => {
        console.error("Error fetching DAG score:", err);
        setError(err.message || "Failed to load DAG score");
      });
  }, []);

  if (error) return <p style={{ color: "red" }}>Error: {error}</p>;
  if (!dagScore) return <p>Loading…</p>;

  const score = dagScore.score as number;
  const passedCount = dagScore.checks.filter((c: any) => c.passed).length;
  const totalChecks = dagScore.checks.length;

  const scoreLabel =
    score > 80 ? "Healthy" : score > 50 ? "Needs attention" : "Poor";
  const showHappy = score > 80;
  const scoreChipStyles =
    score > 80
      ? { bg: "#1F3D26", fg: "#4CAF50" }
      : score > 50
      ? { bg: "#3D341F", fg: "#FFC107" }
      : { bg: "#3A1D1D", fg: "#F44336" };

  return (
    <Box sx={{ fontSize: "12px", color: "#E8E9EA" }}>
      <Typography
        variant="h6"
        sx={{ mb: 2, color: "#E8E9EA", fontWeight: 600 }}
      ></Typography>

      {/* Top: Daggie + summary */}
      <Box
        sx={{
          display: "flex",
          alignItems: "center",
          mb: 2,
          gap: 2,
        }}
      >
        <Box sx={{ flexShrink: 0 }}>
          <Daggie mood={showHappy ? "happy" : score > 80 ? "neutral" : "sad"} />
        </Box>

        <Box>
          <Typography sx={{ fontWeight: 600 }}>
            <strong>DAG:</strong> {dagScore.dag_id}
          </Typography>
          <Typography sx={{ mt: 0.5 }}>
            <strong>Score:</strong> {dagScore.score}% ({dagScore.raw_points} /{" "}
            {dagScore.max_points})
          </Typography>
          <Typography sx={{ mt: 0.5, color: "#9DA3B0" }}>
            {score > 80
              ? "This DAG follows most best practices."
              : score > 50
              ? "This DAG is okay, but some best practices are missing."
              : "This DAG needs attention — several best practices are missing."}
          </Typography>
        </Box>
      </Box>

      {/* Summary panel */}
      <Box
        sx={{
          border: "1px solid #2B2F3A",
          borderRadius: "6px",
          overflow: "hidden",
          mb: 3,
          backgroundColor: "#12141C",
        }}
      >
        <InfoRow label="DAG ID" value={dagScore.dag_id} />

        <InfoRow
          label="Score"
          value={
            <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
              <span>
                {dagScore.score}% ({dagScore.raw_points} / {dagScore.max_points}
                )
              </span>
              <Chip
                label={scoreLabel}
                size="small"
                sx={{
                  backgroundColor: scoreChipStyles.bg,
                  color: scoreChipStyles.fg,
                  height: 20,
                }}
              />
            </Box>
          }
        />

        <InfoRow
          label="Passed checks"
          value={`${passedCount} / ${totalChecks}`}
        />
      </Box>

      {/* Checks panel */}
      <Box
        sx={{
          border: "1px solid #2B2F3A",
          borderRadius: "6px",
          overflow: "hidden",
          backgroundColor: "#12141C",
        }}
      >
        {dagScore.checks.map((check: any, i: number) => (
          <InfoRow
            key={i}
            label={check.name}
            value={
              <Box sx={{ display: "flex", flexDirection: "column", gap: 0.5 }}>
                <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
                  <Chip
                    label={check.passed ? "Passed" : "Failed"}
                    size="small"
                    sx={{
                      backgroundColor: check.passed ? "#1F3D26" : "#3A1D1D",
                      color: check.passed ? "#4CAF50" : "#F44336",
                      height: 20,
                    }}
                  />
                  <span style={{ color: "#9DA3B0" }}>
                    Weight: {check.weight}
                  </span>
                </Box>
                <span style={{ color: "#E8E9EA" }}>{check.reason}</span>
              </Box>
            }
          />
        ))}
      </Box>
    </Box>
  );
}
