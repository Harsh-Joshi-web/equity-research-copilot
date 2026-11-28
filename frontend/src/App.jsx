
import {
  useCallback,
  useEffect,
  useRef,
  useState,
} from "react";

import { checkHealth } from "./services/api";
import { getReports } from "./services/reportService";
import { getApiErrorMessage } from "./utils/apiError";

import ReportUpload from "./components/ReportUpload";
import ReportsList from "./components/ReportsList";

import "./App.css";

const HEALTH_CHECK_INTERVAL = 30000;

function App() {
  const [activeTab, setActiveTab] = useState("Reports");
  const [apiStatus, setApiStatus] = useState("Checking...");

  const [reportsData, setReportsData] = useState(null);
  const [reportsError, setReportsError] = useState("");
  const [isLoadingReports, setIsLoadingReports] =
    useState(true);

  const latestRequestId = useRef(0);

  useEffect(() => {
    let isActive = true;
    let timeoutId;

    const loadHealth = async () => {
      try {
        const result = await checkHealth();

        if (isActive) {
          setApiStatus(result.status);
        }
      } catch {
        if (isActive) {
          setApiStatus("Backend unavailable");
        }
      } finally {
        if (isActive) {
          timeoutId = setTimeout(
            loadHealth,
            HEALTH_CHECK_INTERVAL
          );
        }
      }
    };

    loadHealth();

    return () => {
      isActive = false;
      clearTimeout(timeoutId);
    };
  }, []);

  const loadReports = useCallback(async () => {
    const requestId = ++latestRequestId.current;

    setIsLoadingReports(true);
    setReportsError("");

    try {
      const result = await getReports();

      if (requestId === latestRequestId.current) {
        setReportsData(result);
      }
    } catch (error) {
      console.error("Failed to retrieve reports:", error);

      if (requestId === latestRequestId.current) {
        setReportsError(
          getApiErrorMessage(
            error,
            "Unable to retrieve indexed reports."
          )
        );
      }
    } finally {
      if (requestId === latestRequestId.current) {
        setIsLoadingReports(false);
      }
    }
  }, []);

  useEffect(() => {
    loadReports();

    return () => {
      latestRequestId.current += 1;
    };
  }, [loadReports]);

  const handleUploadSuccess = () => {
    loadReports();
  };

  const tabs = ["Reports", "Research", "Compare"];

  const healthClass =
    apiStatus === "ok"
      ? "health-online"
      : apiStatus === "Checking..."
        ? "health-checking"
        : "health-offline";

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>GenAI Equity Research Copilot</h1>

        <p>
          Analyze financial reports using Generative AI.
        </p>

        <div
          className={`health-indicator ${healthClass}`}
          role="status"
        >
          <span
            className="health-dot"
            aria-hidden="true"
          />

          {apiStatus === "ok"
            ? "Backend online"
            : apiStatus}
        </div>
      </header>

      <nav className="app-nav">
        {tabs.map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={
              activeTab === tab
                ? "nav-button active"
                : "nav-button"
            }
            disabled={activeTab === tab}
          >
            {tab}
          </button>
        ))}
      </nav>

      <main>
        <div hidden={activeTab !== "Reports"}>
          <ReportUpload
            onUploadSuccess={handleUploadSuccess}
          />

          <ReportsList
            reportsData={reportsData}
            isLoading={isLoadingReports}
            error={reportsError}
            onRefresh={loadReports}
          />
        </div>

        {activeTab !== "Reports" && (
          <section className="reports-section">
            <h2>{activeTab}</h2>

            <p>
              {activeTab} functionality coming soon.
            </p>
          </section>
        )}
      </main>
    </div>
  );
}

export default App;
