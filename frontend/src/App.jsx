import { useEffect, useState } from "react";
import "./App.css";

const API_BASE = "";

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`;

  const units = ["KB", "MB", "GB", "TB"];
  let value = bytes;

  for (const unit of units) {
    value /= 1024;

    if (value < 1024) {
      return `${value.toFixed(1)} ${unit}`;
    }
  }

  return `${value.toFixed(1)} PB`;
}

function formatUptime(seconds) {
  const days = Math.floor(seconds / 86400);
  const hours = Math.floor((seconds % 86400) / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);

  return `${days}d ${hours}h ${minutes}m`;
}

function LoginScreen({ onLogin }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [loginError, setLoginError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();

    setLoginError("");
    setLoading(true);

    try {
      await onLogin(username, password);
    } catch (error) {
      setLoginError(error.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="auth-page">
      <div className="auth-card">
        <div className="auth-brand">
          <img
            src="/health-icon.svg"
            alt=""
            className="auth-icon"
          />

          <div>
            <p className="eyebrow">LINUX SYSTEM HEALTH</p>
            <h1>System Dashboard</h1>
          </div>
        </div>

        <div className="auth-heading">
          <h2>Sign in</h2>
          <p>
            Sign in to access system health information.
          </p>
        </div>

        <form onSubmit={handleSubmit}>
          <label>
            Username
            <input
              type="text"
              value={username}
              onChange={(event) => setUsername(event.target.value)}
              autoComplete="username"
              required
            />
          </label>

          <label>
            Password
            <input
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              autoComplete="current-password"
              required
            />
          </label>

          {loginError && (
            <div className="login-error">
              {loginError}
            </div>
          )}

          <button type="submit" disabled={loading}>
            {loading ? "Signing in..." : "Sign in"}
          </button>
        </form>
      </div>
    </main>
  );
}

function App() {
  const [metrics, setMetrics] = useState(null);
  const [processes, setProcesses] = useState([]);
  const [history, setHistory] = useState([]);
  const [error, setError] = useState("");
  const [authenticated, setAuthenticated] = useState(false);
  const [checkingAuth, setCheckingAuth] = useState(true);
  const [username, setUsername] = useState("");

  async function checkAuthentication() {
  try {
    const response = await fetch(`${API_BASE}/api/auth/status`, {
      credentials: "include",
    });

    const data = await response.json();

    setAuthenticated(data.authenticated);

    if (data.authenticated) {
      setUsername(data.username || "");
    }
  } catch {
    setAuthenticated(false);
  } finally {
    setCheckingAuth(false);
  }
}

async function handleLogin(loginUsername, password) {
  let response;

  try {
    response = await fetch(`${API_BASE}/api/login`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      credentials: "include",
      body: JSON.stringify({
        username: loginUsername,
        password,
      }),
    });
  } catch {
    throw new Error(
      "Unable to connect to the backend. Make sure the FastAPI server is running."
    );
  }

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Unable to sign in.");
  }

  setAuthenticated(true);
  setUsername(data.username);
  setError("");
}

async function handleLogout() {
  try {
    await fetch(`${API_BASE}/api/logout`, {
      method: "POST",
      credentials: "include",
    });
  } catch {
    // Even if the logout request fails, clear the local session state.
  }

  setAuthenticated(false);
  setUsername("");
  setMetrics(null);
  setProcesses([]);
  setHistory([]);
  setError("");
}

  async function fetchData() {
    try {
      const [metricsResponse, processesResponse, historyResponse] =
        await Promise.all([
          fetch(`${API_BASE}/api/metrics`, {
            credentials: "include",
          }),
          fetch(`${API_BASE}/api/processes`, {
            credentials: "include",
          }),
          fetch(`${API_BASE}/api/history`, {
            credentials: "include",
          }),
        ]);

      if (
        metricsResponse.status === 401 ||
        processesResponse.status === 401 ||
        historyResponse.status === 401
      ) {
        setAuthenticated(false);
        setUsername("");
        setMetrics(null);
        setProcesses([]);
        setHistory([]);

        return;
      }

      if (
        !metricsResponse.ok ||
        !processesResponse.ok ||
        !historyResponse.ok
      ) {
        throw new Error("Unable to retrieve system data.");
      }

      const metricsData = await metricsResponse.json();
      const processesData = await processesResponse.json();
      const historyData = await historyResponse.json();

      setMetrics(metricsData);
      setProcesses(processesData.processes);
      setHistory(historyData.history);
      setError("");
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    checkAuthentication();
  }, []);

  useEffect(() => {
    if (!authenticated) {
      return;
    }

    fetchData();

    const interval = setInterval(fetchData, 2000);

    return () => clearInterval(interval);
  }, [authenticated]);

  if (checkingAuth) {
    return (
      <main className="auth-page">
        <div className="auth-card">
          <div className="auth-brand">
            <img
              src="/health-icon.svg"
              alt=""
              className="auth-icon"
            />

            <div>
              <p className="eyebrow">LINUX SYSTEM HEALTH</p>
              <h1>System Dashboard</h1>
            </div>
          </div>

          <p className="auth-loading">
            Checking authentication...
          </p>
        </div>
      </main>
    );
  }

  if (!authenticated) {
  return <LoginScreen onLogin={handleLogin} />;
}

  if (error) {
    return (
      <main className="dashboard">
        <header className="header">
          <div className="brand">
            <img
              src="/health-icon.svg"
              alt="Linux System Health"
              className="brand-icon"
            />

            <div>
              <p className="eyebrow">LINUX SYSTEM HEALTH</p>
              <h1>Dashboard</h1>
            </div>
          </div>
        </header>

        <div className="error-card">
          <strong>Backend unavailable</strong>
          <p>{error}</p>
        </div>
      </main>
    );
  }

  if (!metrics) {
    return (
      <main className="dashboard">
        <div className="loading">Loading system metrics...</div>
      </main>
    );
  }

  return (
    <main className="dashboard">
      <header className="header">
        <div>
          <p className="eyebrow">LINUX SYSTEM HEALTH</p>
          <h1>System Dashboard</h1>
          <p className="subtitle">
            Live health information for this Linux machine.
          </p>
        </div>

        <div className="header-actions">
          <div className="user-badge">
            <span className="user-badge-dot" />
            <span>{username}</span>
          </div>

          <div className="status">
            <span className="status-dot" />
            Monitoring active
          </div>

          <button
            type="button"
            className="logout-button"
            onClick={handleLogout}
          >
            Sign out
          </button>
        </div>
      </header>

      <section className="metric-grid">
        <article className="metric-card">
          <span>CPU</span>
          <strong>{metrics.cpu_percent.toFixed(1)}%</strong>
        </article>

        <article className="metric-card">
          <span>Memory</span>
          <strong>{metrics.memory.percent.toFixed(1)}%</strong>
        </article>

        <article className="metric-card">
          <span>Disk</span>
          <strong>{metrics.disk.percent.toFixed(1)}%</strong>
        </article>

        <article className="metric-card">
          <span>Temperature</span>
          <strong>
            {metrics.temperature !== null
              ? `${metrics.temperature}°C`
              : "N/A"}
          </strong>
        </article>
      </section>

      <section className="content-grid">
        <article className="panel">
          <div className="panel-header">
            <div>
              <p className="eyebrow">RESOURCE HISTORY</p>
              <h2>Recent metrics</h2>
            </div>
          </div>

          <div className="history">
            {history.length === 0 ? (
              <p>No historical data yet.</p>
            ) : (
              history.slice(-12).map((item) => (
                <div className="history-row" key={item.recorded_at}>
                  <span>
                    {new Date(item.recorded_at).toLocaleTimeString()}
                  </span>

                  <span>CPU {item.cpu_percent.toFixed(1)}%</span>
                  <span>RAM {item.memory_percent.toFixed(1)}%</span>
                  <span>Disk {item.disk_percent.toFixed(1)}%</span>
                </div>
              ))
            )}
          </div>
        </article>

        <article className="panel">
          <div className="panel-header">
            <div>
              <p className="eyebrow">SYSTEM</p>
              <h2>Runtime information</h2>
            </div>
          </div>

          <div className="system-info">
            <div>
              <span>Uptime</span>
              <strong>{formatUptime(metrics.uptime_seconds)}</strong>
            </div>

            <div>
              <span>Load · 1 min</span>
              <strong>{metrics.load_average["1_minute"].toFixed(2)}</strong>
            </div>

            <div>
              <span>Network received</span>
              <strong>{formatBytes(metrics.network.bytes_received)}</strong>
            </div>

            <div>
              <span>Network sent</span>
              <strong>{formatBytes(metrics.network.bytes_sent)}</strong>
            </div>
          </div>
        </article>
      </section>

      <section className="panel processes-panel">
        <div className="panel-header">
          <div>
            <p className="eyebrow">PROCESSES</p>
            <h2>Top CPU processes</h2>
          </div>
        </div>

        <div className="process-table">
          <div className="table-row table-heading">
            <span>PID</span>
            <span>Process</span>
            <span>CPU</span>
            <span>Memory</span>
          </div>

          {processes.map((process) => (
            <div className="table-row" key={process.pid}>
              <span>{process.pid}</span>
              <span>{process.name}</span>
              <span>{process.cpu_percent.toFixed(1)}%</span>
              <span>{process.memory_percent.toFixed(1)}%</span>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}

export default App;