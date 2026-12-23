import { useEffect, useState } from "react";

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  LineChart,
  Line
} from "recharts";

import { getMonitoringSummary } from "../services/api";

import "./MonitoringDashboard.css";


function percentage(value) {
  if (value === null || value === undefined) {
    return "N/A";
  }

  return `${(value * 100).toFixed(2)}%`;
}

function change(value, unit = "%") {
  if (value === null || value === undefined) {
    return "N/A";
  }

  const sign = value > 0 ? "+" : "";

  return `${sign}${value.toFixed(2)}${unit}`;
}

function amount(value) {
  return Number(value).toFixed(2);
}


function ComparisonCard({
  title,
  earlier,
  later,
  difference,
  unit = "%"
}) {
  return (
    <div className="drift-metric-card">

      <span className="drift-metric-title">
        {title}
      </span>

      <div className="drift-comparison-values">

        <div>
          <span>EARLIER</span>
          <strong>{earlier}</strong>
        </div>

        <div>
          <span>LATER</span>
          <strong>{later}</strong>
        </div>

      </div>

      <div className="drift-change">

        CHANGE

        <strong>
          {change(difference, unit)}
        </strong>

      </div>

    </div>
  );
}


function ConfusionMatrix({ title, matrix }) {
  return (

    <div className="drift-panel">

      <div className="drift-panel-heading">
        <h3>{title}</h3>
        <span>BENCHMARK LABELS</span>
      </div>

      <div className="confusion-grid">

        <div className="confusion-cell">
          <strong>{matrix.true_negatives.toLocaleString("en-IN")}</strong>
          <span>True Negatives</span>
        </div>

        <div className="confusion-cell">
          <strong>{matrix.false_positives.toLocaleString("en-IN")}</strong>
          <span>False Positives</span>
        </div>

        <div className="confusion-cell">
          <strong>{matrix.false_negatives.toLocaleString("en-IN")}</strong>
          <span>False Negatives</span>
        </div>

        <div className="confusion-cell">
          <strong>{matrix.true_positives.toLocaleString("en-IN")}</strong>
          <span>True Positives</span>
        </div>

      </div>

    </div>
  );
}


export default function MonitoringDashboard() {

  const [data, setData] = useState(null);

  const [loading, setLoading] = useState(true);

  const [error, setError] = useState("");


  useEffect(() => {

    let active = true;

    async function loadMonitoring() {

      try {

        setLoading(true);

        const result = await getMonitoringSummary();

        if (active) {
          setData(result);
          setError("");
        }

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

    loadMonitoring();

    return () => {
      active = false;
    };

  }, []);


  if (loading) {
    return (
      <div className="drift-loading">
        CALCULATING TRANSACTION BEHAVIOUR...
      </div>
    );
  }


  if (error) {
    return (
      <div className="drift-error">
        <h3>Monitoring data unavailable</h3>
        <p>{error}</p>
        <p>Check that FastAPI is running on port 8080.</p>
      </div>
    );
  }


  const earlier = data.windows.earlier;

  const later = data.windows.later;

  const comparison = data.comparison;


  // Prepare data directly from API response.

  const activityData = [

    {
      metric: "Transaction volume",
      earlier: earlier.transactions,
      later: later.transactions
    },

    {
      metric: "Average per step",
      earlier: earlier.transactions_per_step,
      later: later.transactions_per_step
    }

  ];


  const amountData = [

    {
      metric: "Average",
      earlier:
        earlier.transaction_statistics.average_amount,
      later:
        later.transaction_statistics.average_amount
    },

    {
      metric: "Median",
      earlier:
        earlier.transaction_statistics.median_amount,
      later:
        later.transaction_statistics.median_amount
    },

    {
      metric: "90th percentile",
      earlier:
        earlier.transaction_statistics.p90_amount,
      later:
        later.transaction_statistics.p90_amount
    }

  ];


  const detectionData = [

    {
      metric: "Alert rate",
      earlier:
        earlier.detection_statistics.alert_rate * 100,
      later:
        later.detection_statistics.alert_rate * 100
    },

    {
      metric: "Fraud prevalence",
      earlier:
        earlier.detection_statistics.fraud_prevalence * 100,
      later:
        later.detection_statistics.fraud_prevalence * 100
    }

  ];


  const performanceData = [

    {
      metric: "Precision",
      earlier:
        earlier.model_performance.precision * 100,
      later:
        later.model_performance.precision * 100
    },

    {
      metric: "Recall",
      earlier:
        earlier.model_performance.recall * 100,
      later:
        later.model_performance.recall * 100
    },

    {
      metric: "F1-score",
      earlier:
        earlier.model_performance.f1_score * 100,
      later:
        later.model_performance.f1_score * 100
    }

  ];


  return (

    <div className="drift-page">


      {/* HEADER */}

      <div className="drift-page-header">

        <div>

          <div className="eyebrow">
            ADAPTIVE MONITORING ENGINE
          </div>

          <h2>Drift Intelligence</h2>

          <p>
            Analyse changes in transaction behaviour
            and detection performance across time.
          </p>

        </div>

        <div className="monitor-status">
          <span />
          HISTORICAL COMPARISON
        </div>

      </div>


      {/* TIME WINDOWS */}

      <div className="window-banner">

        <div>
          <span>EARLIER WINDOW</span>

          <strong>
            Steps {earlier.step_range.start}–{earlier.step_range.end}
          </strong>

          <small>
            {earlier.transactions.toLocaleString("en-IN")} transactions
          </small>
        </div>

        <div className="window-separator">
          COMPARED WITH
        </div>

        <div>
          <span>LATER WINDOW</span>

          <strong>
            Steps {later.step_range.start}–{later.step_range.end}
          </strong>

          <small>
            {later.transactions.toLocaleString("en-IN")} transactions
          </small>
        </div>

      </div>


      {/* KEY METRICS */}

      <div className="drift-section-heading">
        <div>
          <div className="eyebrow">BEHAVIOURAL CHANGES</div>
          <h3>Transaction Intelligence</h3>
        </div>
      </div>


      <div className="drift-metrics-grid">

        <ComparisonCard
          title="AVERAGE TRANSACTION AMOUNT"
          earlier={amount(earlier.transaction_statistics.average_amount)}
          later={amount(later.transaction_statistics.average_amount)}
          difference={comparison.average_amount.change_pct}
        />

        <ComparisonCard
          title="MEDIAN TRANSACTION AMOUNT"
          earlier={amount(earlier.transaction_statistics.median_amount)}
          later={amount(later.transaction_statistics.median_amount)}
          difference={comparison.median_amount.change_pct}
        />

        <ComparisonCard
          title="ALERT RATE"
          earlier={percentage(earlier.detection_statistics.alert_rate)}
          later={percentage(later.detection_statistics.alert_rate)}
          difference={comparison.alert_rate.change_percentage_points}
          unit=" pp"
        />

        <ComparisonCard
          title="MODEL RECALL"
          earlier={percentage(earlier.model_performance.recall)}
          later={percentage(later.model_performance.recall)}
          difference={comparison.recall.change_percentage_points}
          unit=" pp"
        />

      </div>


      {/* TRANSACTION VOLUME */}

      <div className="drift-charts-grid">

        <div className="drift-panel">

          <div className="drift-panel-heading">

            <div>
              <h3>Transaction Volume</h3>
              <p>Activity across the two historical windows</p>
            </div>

            <span>ACTIVITY</span>

          </div>

          <div className="drift-chart">

            <ResponsiveContainer width="100%" height="100%">

              <BarChart data={activityData}>

                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="#25364a"
                />

                <XAxis
                  dataKey="metric"
                  stroke="#91a4b8"
                  tick={{ fontSize: 10 }}
                />

                <YAxis
                  stroke="#91a4b8"
                  tick={{ fontSize: 10 }}
                />

                <Tooltip />

                <Legend />

                <Bar
                  dataKey="earlier"
                  name="Earlier"
                  fill="#3b82f6"
                  radius={[4, 4, 0, 0]}
                />

                <Bar
                  dataKey="later"
                  name="Later"
                  fill="#22c5a4"
                  radius={[4, 4, 0, 0]}
                />

              </BarChart>

            </ResponsiveContainer>

          </div>

          <div className="drift-chart-note">
            Average transaction volume per step changed by
            {" "}
            <strong>
              {change(
                comparison.transaction_volume
                  .average_transactions_per_step_change_pct
              )}
            </strong>.
          </div>

        </div>


        {/* AMOUNT DISTRIBUTION */}

        <div className="drift-panel">

          <div className="drift-panel-heading">

            <div>
              <h3>Amount Distribution</h3>
              <p>Transaction value comparisons</p>
            </div>

            <span>BEHAVIOUR</span>

          </div>

          <div className="drift-chart">

            <ResponsiveContainer width="100%" height="100%">

              <BarChart data={amountData}>

                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="#25364a"
                />

                <XAxis
                  dataKey="metric"
                  stroke="#91a4b8"
                  tick={{ fontSize: 10 }}
                />

                <YAxis
                  stroke="#91a4b8"
                  tick={{ fontSize: 10 }}
                />

                <Tooltip />

                <Legend />

                <Bar
                  dataKey="earlier"
                  name="Earlier"
                  fill="#3b82f6"
                  radius={[4, 4, 0, 0]}
                />

                <Bar
                  dataKey="later"
                  name="Later"
                  fill="#22c5a4"
                  radius={[4, 4, 0, 0]}
                />

              </BarChart>

            </ResponsiveContainer>

          </div>

          <div className="drift-chart-note">
            The average, median and 90th percentile
            all decreased slightly.
          </div>

        </div>

      </div>


      {/* DETECTION */}

      <div className="drift-section-heading">

        <div>
          <div className="eyebrow">DETECTION MONITORING</div>
          <h3>Alert Behaviour</h3>
        </div>

      </div>


      <div className="drift-panel">

        <div className="drift-panel-heading">

          <div>
            <h3>Alert Rate vs Fraud Prevalence</h3>

            <p>
              Comparison using the original labelled benchmark data.
            </p>
          </div>

          <span>LABELLED EVALUATION</span>

        </div>

        <div className="drift-chart">

          <ResponsiveContainer width="100%" height="100%">

            <BarChart data={detectionData}>

              <CartesianGrid
                strokeDasharray="3 3"
                stroke="#25364a"
              />

              <XAxis
                dataKey="metric"
                stroke="#91a4b8"
                tick={{ fontSize: 11 }}
              />

              <YAxis
                stroke="#91a4b8"
                tick={{ fontSize: 10 }}
                unit="%"
              />

              <Tooltip formatter={(value) => `${Number(value).toFixed(2)}%`} />

              <Legend />

              <Bar
                dataKey="earlier"
                name="Earlier"
                fill="#3b82f6"
                radius={[4, 4, 0, 0]}
              />

              <Bar
                dataKey="later"
                name="Later"
                fill="#22c5a4"
                radius={[4, 4, 0, 0]}
              />

            </BarChart>

          </ResponsiveContainer>

        </div>

      </div>


      {/* MODEL PERFORMANCE */}

      <div className="drift-section-heading">

        <div>
          <div className="eyebrow">MODEL HEALTH</div>
          <h3>Detection Performance</h3>
        </div>

      </div>


      <div className="drift-panel">

        <div className="drift-panel-heading">

          <div>
            <h3>Precision, Recall and F1-score</h3>

            <p>
              Performance calculated independently for each window.
            </p>
          </div>

          <span>RETROSPECTIVE METRICS</span>

        </div>

        <div className="drift-chart">

          <ResponsiveContainer width="100%" height="100%">

            <BarChart data={performanceData}>

              <CartesianGrid
                strokeDasharray="3 3"
                stroke="#25364a"
              />

              <XAxis
                dataKey="metric"
                stroke="#91a4b8"
                tick={{ fontSize: 11 }}
              />

              <YAxis
                stroke="#91a4b8"
                tick={{ fontSize: 10 }}
                domain={[0, 100]}
              />

              <Tooltip
                formatter={(value) => `${Number(value).toFixed(2)}%`}
              />

              <Legend />

              <Bar
                dataKey="earlier"
                name="Earlier"
                fill="#3b82f6"
                radius={[4, 4, 0, 0]}
              />

              <Bar
                dataKey="later"
                name="Later"
                fill="#22c5a4"
                radius={[4, 4, 0, 0]}
              />

            </BarChart>

          </ResponsiveContainer>

        </div>

      </div>


      {/* CONFUSION MATRICES */}

      <div className="drift-section-heading">

        <div>
          <div className="eyebrow">EVALUATION EVIDENCE</div>
          <h3>Confusion Matrices</h3>
        </div>

      </div>


      <div className="drift-metrics-grid confusion-matrices">

        <ConfusionMatrix
          title="Earlier Window"
          matrix={earlier.confusion_matrix}
        />

        <ConfusionMatrix
          title="Later Window"
          matrix={later.confusion_matrix}
        />

      </div>


      {/* INTERPRETATION */}

      <div className="drift-section-heading">

        <div>
          <div className="eyebrow">ANALYST INSIGHTS</div>
          <h3>Change Interpretation</h3>
        </div>

      </div>


      <div className="drift-interpretation-grid">

        <div className="drift-panel interpretation-panel">

          <h3>Observed Changes</h3>

          <ul>

            {data.interpretation.map((item, index) => (

              <li key={index}>
                {item}
              </li>

            ))}

          </ul>

        </div>


        <div className="drift-panel limitation-panel">

          <h3>Limitations & Cautions</h3>

          <ul>

            {data.limitations.map((item, index) => (

              <li key={index}>
                {item}
              </li>

            ))}

          </ul>

        </div>

      </div>


      <div className="monitoring-disclaimer">

        <strong>MONITORING NOTICE</strong>

        <p>
          These results represent retrospective comparisons
          of synthetic BankSim transactions. Changes in
          transaction distributions and detection performance
          are monitoring signals, not proof of fraud or
          concept drift. Model adaptation requires further
          evaluation and human approval.
        </p>

      </div>


    </div>

  );

}