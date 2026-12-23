import { useEffect, useState } from "react";

import {
  getOverview,
  getAlerts,
  getInvestigation
} from "./services/api";

import MetricCard from "./components/MetricCard";
import AlertsTable from "./components/AlertsTable";
import RelationshipGraph from "./components/RelationshipGraph";
import Timeline from "./components/Timeline";

import "./App.css";


function formatAmount(value) {
  return Number(value).toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  });
}


export default function App() {

  const [overview, setOverview] = useState(null);

  const [alerts, setAlerts] = useState([]);

  const [selectedId, setSelectedId] = useState("");

  const [investigation, setInvestigation] = useState(null);

  const [search, setSearch] = useState("");

  const [loading, setLoading] = useState(true);

  const [investigationLoading, setInvestigationLoading] =
    useState(false);

  const [error, setError] = useState("");

  const [investigationError, setInvestigationError] = useState("");

  const [refreshKey, setRefreshKey] = useState(0);


  // ------------------------------------------------
  // Load dashboard statistics and alerts
  // ------------------------------------------------

  useEffect(() => {

    let active = true;

    async function loadDashboard() {

      setLoading(true);
      setError("");

      try {

        const [overviewData, alertData] =
          await Promise.all([
            getOverview(),
            getAlerts(50, 0)
          ]);

        if (!active) return;

        setOverview(overviewData);

        setAlerts(alertData.alerts || []);

        setSelectedId((current) => {

          const currentExists = alertData.alerts?.some(
            (alert) => alert.transaction_id === current
          );

          return currentExists
            ? current
            : alertData.alerts?.[0]?.transaction_id || "";

        });

      } catch (err) {

        if (active) {
          setError(err.message);
        }

      } finally {

        if (active) {
          setLoading(false);
        }

      }
    }

    loadDashboard();

    return () => {
      active = false;
    };

  }, [refreshKey]);


  // ------------------------------------------------
  // Load selected transaction investigation
  // ------------------------------------------------

  useEffect(() => {

    let active = true;

    async function loadInvestigation() {

      if (!selectedId) {
        setInvestigation(null);
        return;
      }

      setInvestigationLoading(true);
      setInvestigationError("");

      try {

        const data = await getInvestigation(selectedId);

        if (active) {
          setInvestigation(data);
        }

      } catch (err) {

        if (active) {
          setInvestigationError(err.message);
          setInvestigation(null);
        }

      } finally {

        if (active) {
          setInvestigationLoading(false);
        }

      }
    }

    loadInvestigation();

    return () => {
      active = false;
    };

  }, [selectedId, refreshKey]);


  // ------------------------------------------------
  // Calculated dashboard metrics
  // ------------------------------------------------

  const transactionCount =
    overview?.transactions_evaluated || 0;

  const alertCount =
    overview?.flagged_transactions || 0;

  const alertRate =
    transactionCount > 0
      ? ((alertCount / transactionCount) * 100).toFixed(2)
      : "0.00";

  const selectedTransaction =
    investigation?.transaction;


  // ------------------------------------------------
  // Render application
  // ------------------------------------------------

  return (

    <div className="app-shell">

      {/* SIDEBAR */}

      <aside className="sidebar">

        <div className="brand">

          <div className="brand-symbol">
            S
          </div>

          <div>
            <h1>SENTINEL</h1>
            <span>FINANCIAL INTELLIGENCE</span>
          </div>

        </div>


        <div className="sidebar-section-label">
          WORKSPACE
        </div>


        <nav className="sidebar-nav">

          <div className="nav-item active">
            <span>◈</span>
            Intelligence Dashboard
          </div>

          <div className="nav-item">
            <span>⌕</span>
            Detection Centre
          </div>

          <div className="nav-item">
            <span>◎</span>
            Investigation Centre
          </div>

          <div className="nav-item">
            <span>⌘</span>
            Relationship Network
          </div>

          <div className="nav-item">
            <span>◷</span>
            Drift Intelligence
          </div>

          <div className="nav-item">
            <span>▤</span>
            Case Management
          </div>

        </nav>


        <div className="sidebar-bottom">

          <div className="connection-indicator">
            <span className="connection-dot" />

            <div>
              <strong>Backend Connected</strong>
              <small>Local development environment</small>
            </div>
          </div>

          <div className="sidebar-footer">
            SENTINEL PROTOTYPE · v0.1.0
          </div>

        </div>

      </aside>


      {/* MAIN CONTENT */}

      <main className="main-content">

        <header className="topbar">

          <div className="breadcrumb">
            SENTINEL <span>/</span> INTELLIGENCE
          </div>

          <div className="topbar-right">

            <span className="environment-badge">
              <i />
              BENCHMARK MODE
            </span>

            <button
              className="refresh-button"
              onClick={() =>
                setRefreshKey((value) => value + 1)
              }
            >
              ↻ Refresh
            </button>

          </div>

        </header>


        <div className="page-content">

          <section className="page-heading">

            <div>

              <div className="eyebrow">
                FINANCIAL CRIME INTELLIGENCE PLATFORM
              </div>

              <h2>Intelligence Dashboard</h2>

              <p>
                Detect suspicious activity. Investigate connections.
                Understand evolving transaction behaviour.
              </p>

            </div>

            <div className="dataset-indicator">
              <span className="dataset-dot" />
              BANKSIM DATASET
            </div>

          </section>


          {/* ERROR */}

          {error && (

            <div className="error-banner">
              <strong>Backend connection failed</strong>

              <span>{error}</span>

              <small>
                Ensure FastAPI is running on port 8080.
              </small>
            </div>

          )}


          {/* METRICS */}

          <section className="metrics-grid">

            <MetricCard
              label="TRANSACTIONS EVALUATED"
              value={
                loading
                  ? "..."
                  : transactionCount.toLocaleString("en-IN")
              }
              description="Held-out test period"
              icon="▤"
            />

            <MetricCard
              label="FLAGGED TRANSACTIONS"
              value={
                loading
                  ? "..."
                  : alertCount.toLocaleString("en-IN")
              }
              description="Model-generated alerts"
              icon="⚑"
            />

            <MetricCard
              label="ALERT RATE"
              value={
                loading
                  ? "..."
                  : `${alertRate}%`
              }
              description="Share of evaluated transactions flagged"
              icon="◷"
            />

            <MetricCard
              label="DETECTION THRESHOLD"
              value={
                overview
                  ? Number(
                      overview.selected_threshold
                    ).toFixed(3)
                  : "..."
              }
              description="Selected on validation data"
              icon="⌁"
            />

          </section>


          {/* ALERTS */}

          <section className="workspace-section">

            <AlertsTable
              alerts={alerts}
              selectedId={selectedId}
              onSelect={setSelectedId}
              search={search}
              setSearch={setSearch}
              loading={loading}
            />

          </section>


          {/* INVESTIGATION */}

          <section className="investigation-section">

            <div className="section-heading">

              <div>
                <div className="eyebrow">
                  CASE INTELLIGENCE
                </div>

                <h2>Investigation Workspace</h2>

                <p>
                  Evidence and relationships associated with
                  the selected alert.
                </p>
              </div>

              {selectedTransaction && (

                <span className="selected-case-badge">
                  {selectedTransaction.transaction_id}
                </span>

              )}

            </div>


            {investigationLoading && (

              <div className="loading-panel">
                Retrieving transaction intelligence...
              </div>

            )}


            {investigationError && (

              <div className="error-banner">
                {investigationError}
              </div>

            )}


            {!investigationLoading &&
              !investigationError &&
              selectedTransaction && (

              <>

                {/* TRANSACTION DETAILS */}

                <div className="panel transaction-panel">

                  <div className="transaction-header">

                    <div>
                      <div className="eyebrow">
                        SELECTED TRANSACTION
                      </div>

                      <h3>
                        {selectedTransaction.transaction_id}
                      </h3>
                    </div>

                    <div className="flag-status">
                      <span />
                      FLAGGED FOR INVESTIGATION
                    </div>

                  </div>


                  <div className="transaction-details-grid">

                    <div>
                      <span>CUSTOMER</span>
                      <strong>
                        {selectedTransaction.customer}
                      </strong>
                    </div>

                    <div>
                      <span>MERCHANT</span>
                      <strong>
                        {selectedTransaction.merchant}
                      </strong>
                    </div>

                    <div>
                      <span>TRANSACTION AMOUNT</span>
                      <strong>
                        {formatAmount(selectedTransaction.amount)}
                      </strong>
                    </div>

                    <div>
                      <span>SIMULATION STEP</span>
                      <strong>
                        {selectedTransaction.step}
                      </strong>
                    </div>

                    <div>
                      <span>MODEL SCORE</span>
                      <strong className="score-value">
                        {
                          (
                            selectedTransaction.fraud_probability *
                            100
                          ).toFixed(2)
                        }%
                      </strong>
                    </div>

                    <div>
                      <span>CATEGORY</span>
                      <strong>
                        {selectedTransaction.category
                          .replace("es_", "")
                          .replaceAll("_", " ")}
                      </strong>
                    </div>

                  </div>

                </div>


                {/* RELATIONSHIP SUMMARY */}

                <div className="relationship-summary">

                  <div className="summary-card">
                    <span>CUSTOMER HISTORY MATCHES</span>

                    <strong>
                      {investigation.relationship_summary
                        .customer_related_transactions}
                    </strong>
                  </div>

                  <div className="summary-card">
                    <span>MERCHANT HISTORY MATCHES</span>

                    <strong>
                      {investigation.relationship_summary
                        .merchant_related_transactions}
                    </strong>
                  </div>

                  <div className="summary-card">
                    <span>TIMELINE RECORDS RETURNED</span>

                    <strong>
                      {investigation.timeline.length}
                    </strong>
                  </div>

                </div>


                {/* GRAPH AND TIMELINE */}

                <div className="evidence-grid">

                  <div className="panel evidence-panel">

                    <div className="panel-heading">

                      <div>
                        <div className="eyebrow">
                          ENTITY INTELLIGENCE
                        </div>

                        <h2>Relationship Network</h2>

                        <p>
                          Actual customer–merchant transaction links.
                        </p>
                      </div>

                      <span className="count-badge">
                        {investigation.graph.nodes.length} nodes
                      </span>

                    </div>

                    <RelationshipGraph
                      graph={investigation.graph}
                    />

                  </div>


                  <div className="panel evidence-panel timeline-panel">

                    <div className="panel-heading">

                      <div>
                        <div className="eyebrow">
                          EVENT RECONSTRUCTION
                        </div>

                        <h2>Transaction Timeline</h2>

                        <p>
                          Events ordered by simulation step.
                        </p>
                      </div>

                    </div>

                    <Timeline
                      events={investigation.timeline}
                      selectedTransactionId={
                        selectedTransaction.transaction_id
                      }
                    />

                  </div>

                </div>


                <div className="investigation-disclaimer">
                  <strong>IMPORTANT — INVESTIGATION CONTEXT</strong>

                  <p>
                    A model alert or relationship is not proof of
                    financial crime. This is a retrospective
                    benchmark investigation. Later events are shown
                    for analysis and were not necessarily available
                    when the original transaction occurred.
                  </p>
                </div>

              </>

            )}


            {!loading &&
              !investigationLoading &&
              !selectedTransaction &&
              !error && (

              <div className="empty-state">
                Select a flagged transaction to begin investigation.
              </div>

            )}

          </section>


          <footer className="app-footer">
            SENTINEL · ADAPTIVE FINANCIAL CRIME INTELLIGENCE
            <span>WCE HACKATHON 2027</span>
          </footer>

        </div>

      </main>

    </div>

  );

}