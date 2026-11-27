
import { useEffect, useState } from "react";
import {
  Activity,
  Building2,
  FileText,
  Search,
  ChevronDown,
  ChevronUp
} from "lucide-react";
import "./App.css";

const API = "http://127.0.0.1:8000";
const WS = "ws://127.0.0.1:8000/ws";

function App() {
  const [summaries, setSummaries] = useState([]);
  const [connected, setConnected] = useState(false);
  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState(null);

  useEffect(() => {
    let socket;
    let timer;
    let stopped = false;

    fetch(`${API}/summaries`)
      .then(res => res.json())
      .then(setSummaries)
      .catch(console.error);

    function connect() {
      socket = new WebSocket(WS);

      socket.onopen = () => setConnected(true);

      socket.onmessage = event => {
        setSummaries(JSON.parse(event.data));
      };

      socket.onclose = () => {
        setConnected(false);

        if (!stopped) {
          timer = setTimeout(connect, 3000);
        }
      };

      socket.onerror = () => socket.close();
    }

    connect();

    return () => {
      stopped = true;
      clearTimeout(timer);
      socket?.close();
    };
  }, []);

  const companies = new Set(
    summaries.map(item => item.summary.nse_symbol || item.company)
      .filter(Boolean)
  );

  const filtered = summaries.filter(item =>
    `${item.company} ${item.summary.nse_symbol} ${item.quarter}`
      .toLowerCase()
      .includes(search.toLowerCase())
  );

  function renderSection(title, items) {
    return (
      <section className="section">
        <h3>{title}</h3>

        {!items?.length ? (
          <p className="muted">Not disclosed</p>
        ) : (
          items.map((item, index) => (
            <div className="detail" key={index}>
              {typeof item === "object" && item !== null ? (
                Object.entries(item).map(([key, value]) => (
                  <p key={key}>
                    <strong>{key.replaceAll("_", " ")}: </strong>
                    {value || "Not disclosed"}
                  </p>
                ))
              ) : (
                <p>{item}</p>
              )}
            </div>
          ))
        )}
      </section>
    );
  }

  return (
    <div className="dashboard">
      <header>
        <div>
          <h1><Activity /> Concall Intelligence</h1>
          <p>AI-powered earnings call intelligence</p>
        </div>

        <span className={connected ? "live" : "offline"}>
          {connected ? "● Live" : "● Disconnected"}
        </span>
      </header>

      <div className="stats">
        <div className="stat">
          <FileText />
          <p>Total Summaries</p>
          <h2>{summaries.length}</h2>
        </div>

        <div className="stat">
          <Building2 />
          <p>Companies</p>
          <h2>{companies.size}</h2>
        </div>

        <div className="stat">
          <Activity />
          <p>Exchanges Monitored</p>
          <h2>2</h2>
        </div>
      </div>

      <div className="search">
        <Search size={20} />
        <input
          placeholder="Search company or symbol..."
          value={search}
          onChange={e => setSearch(e.target.value)}
        />
      </div>

      <h2 className="heading">Earnings Call Summaries</h2>

      {!filtered.length && (
        <p className="muted">No summaries found.</p>
      )}

      {filtered.map(item => {
        const summary = item.summary;
        const expanded = selected === item.id;

        return (
          <article className="company" key={item.id}>
            <button
              className="company-header"
              onClick={() =>
                setSelected(expanded ? null : item.id)
              }
            >
              <div>
                <h2>{item.company || "Unknown company"}</h2>

                <p>
                  {summary.nse_symbol} ·
                  {" "}{item.quarter || "Unknown quarter"} ·
                  {" "}{summary.source || "Unknown source"}
                </p>
              </div>

              {expanded ? <ChevronUp /> : <ChevronDown />}
            </button>

            {expanded && (
              <div className="content">
                <p className="muted">
                  Call Date: {item.call_date || "Not disclosed"}
                </p>

                {summary.source_url && (
                  <a
                    href={summary.source_url}
                    target="_blank"
                    rel="noreferrer"
                  >
                    View Original Transcript
                  </a>
                )}

                {renderSection("Executive Summary", summary.tldr)}
                {renderSection("Key Financial Metrics", summary.key_metrics)}
                {renderSection("Management Commentary", summary.management_commentary)}
                {renderSection("Guidance", summary.guidance)}
                {renderSection("Segment Performance", summary.segment_performance)}
                {renderSection("Analyst Q&A", summary.notable_qa)}
                {renderSection("Risks", summary.risks)}
              </div>
            )}
          </article>
        );
      })}

      <footer>
        Concall Intelligence · NSE & BSE · AI Generated Summaries
      </footer>
    </div>
  );
}

export default App;
