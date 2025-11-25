// src/App.jsx
import React, { useEffect, useState } from 'react';
import API from "./api";

export default function App() {
  const [msg, setMsg] = useState("Loading...");

  useEffect(() => {
    // call root endpoint that returns the simple message
    API.get("/")
      .then((res) => {
        setMsg(JSON.stringify(res.data, null, 2));
      })
      .catch((err) => {
        console.error("API error:", err);
        setMsg("Failed to fetch API. Open DevTools console for details.");
      });
  }, []);

  return (
    <div style={{ padding: 30, fontFamily: "system-ui, sans-serif" }}>
      <h1>Frontend connected to Flask?</h1>
      <pre style={{ background: "#111", color: "#fff", padding: 12 }}>
        {msg}
      </pre>
    </div>
  );
}
