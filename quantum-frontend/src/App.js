import React, { useState } from "react";

function App() {
  const [prompt, setPrompt] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const generateCircuit = async () => {
    if (!prompt) return;

    setLoading(true);
    setResult(null);

    try {
      const response = await fetch("http://127.0.0.1:8000/generate", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          username: "testuser",   // 🔥 REQUIRED
          prompt: prompt,
          mode: "ideal"
        }),
      });

      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(errorText);
      }

      const data = await response.json();
      setResult(data);
    } catch (error) {
      alert("Error connecting to backend");
      console.error(error);
    }

    setLoading(false);
  };

  return (
    <div style={{ padding: "40px", fontFamily: "Arial" }}>
      <h1>AI Quantum Circuit Studio ⚛️</h1>

      <input
        type="text"
        placeholder="Enter prompt (e.g., Create 4 qubit GHZ state)"
        value={prompt}
        onChange={(e) => setPrompt(e.target.value)}
        style={{ width: "400px", padding: "10px" }}
      />

      <button
        onClick={generateCircuit}
        style={{ marginLeft: "10px", padding: "10px" }}
      >
        Generate
      </button>

      {loading && <p>Generating quantum circuit...</p>}

      {result && (
        <div style={{ marginTop: "30px" }}>

          <h2>Measurement Results</h2>
          <pre>
            {JSON.stringify(result.measurement_results, null, 2)}
          </pre>

          <h2>Circuit Depth</h2>
          <p>{result.circuit_depth}</p>

          <h2>Gate Count</h2>
          <p>{result.gate_count}</p>

          <h2>Histogram</h2>
          <img
            src={`data:image/png;base64,${result.histogram_image}`}
            alt="Histogram"
            width="500"
            style={{ border: "2px solid black", marginTop: "10px" }}
          />

          <h2>Circuit Diagram</h2>
          <img
            src={`data:image/png;base64,${result.circuit_image}`}
            alt="Circuit"
            width="600"
            style={{ border: "2px solid black", marginTop: "10px" }}
          />

          <h2>AI Explanation</h2>
          <p>{result.ai_explanation}</p>

          <h2>Research Report</h2>
          <p>{result.research_report}</p>

        </div>
      )}
    </div>
  );
}

export default App;
