import { useEffect, useState } from "react";
import { api, getApiErrorMessage } from "../api/client";
import Graph from "../components/Graph";

export default function MatchesPage() {
  const [userId, setUserId] = useState("");
  const [mode, setMode] = useState("mutual"); // "mutual" | "mentors" | "mentees" (if you added those routes)
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    document.getElementById("userIdInput")?.focus();
  }, []);

  const fetchMatches = async () => {
    if (!userId) return alert("Paste your user_id (from POST /users) first.");
    setError(null);
    setLoading(true);
    try {
      const url = `/users/${userId}/matches`;
      console.log("Calling:", (api.defaults.baseURL || "") + url, { mode, limit: 12 });
      const res = await api.get(url, { params: { mode, limit: 12 } });
      setData(res.data);
    } catch (err) {
      setError(getApiErrorMessage(err));
      setData(null);
    } finally {
      setLoading(false);
    }
  };

  const graphPayload =
    data && {
      meId: data.user_id,
      meName: "You",
      matches: data.results || [],
    };

  return (
    <div style={{ padding: 16, fontFamily: "Inter, system-ui, sans-serif" }}>
      <h1 style={{ fontSize: 24, marginBottom: 12 }}>SynapseNet • Matches</h1>

      <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap", marginBottom: 12 }}>
        <input
          id="userIdInput"
          placeholder="Enter your user_id (from POST /users response)"
          value={userId}
          onChange={(e) => setUserId(e.target.value.trim())}
          style={{ padding: "8px 10px", minWidth: 360, border: "1px solid #d1d5db", borderRadius: 8 }}
        />

        <select
          value={mode}
          onChange={(e) => setMode(e.target.value)}
          style={{ padding: "8px 10px", border: "1px solid #d1d5db", borderRadius: 8 }}
          title="Match mode"
        >
          <option value="mutual">Mutual</option>
          <option value="mentors">Mentors (they can teach you)</option>
          <option value="mentees">Mentees (they want your skills)</option>
        </select>

        <button
          onClick={fetchMatches}
          disabled={!userId || loading}
          style={{
            padding: "8px 14px",
            borderRadius: 8,
            border: "1px solid #111827",
            background: "#111827",
            color: "#fff",
            cursor: loading || !userId ? "not-allowed" : "pointer",
          }}
        >
          {loading ? "Loading..." : "Fetch Matches"}
        </button>
      </div>

      {error && (
        <div style={{ color: "#dc2626", marginBottom: 8 }}>
          {error}
        </div>
      )}

      {!graphPayload && !loading && (
        <div style={{ color: "#6b7280", marginBottom: 12 }}>
          Paste your <code>user_id</code> from <b>POST /users</b> and click <b>Fetch Matches</b>.
        </div>
      )}

      {graphPayload && <Graph data={graphPayload} width={900} height={560} />}
    </div>
  );
}
