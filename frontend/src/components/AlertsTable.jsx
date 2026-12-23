function formatAmount(value) {
  return Number(value).toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  });
}

function formatCategory(value) {
  return String(value || "")
    .replace(/^es_/, "")
    .replaceAll("_", " ");
}

export default function AlertsTable({
  alerts,
  selectedId,
  onSelect,
  search,
  setSearch,
  loading
}) {
  const filteredAlerts = alerts.filter((alert) => {
    const query = search.toLowerCase();

    return (
      alert.transaction_id.toLowerCase().includes(query) ||
      alert.customer.toLowerCase().includes(query) ||
      alert.merchant.toLowerCase().includes(query)
    );
  });

  return (
    <section className="panel alerts-panel">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">DETECTION CENTRE</div>
          <h2>Flagged Transactions</h2>
          <p>Model-generated alerts awaiting investigation.</p>
        </div>

        <span className="count-badge">
          {filteredAlerts.length} shown
        </span>
      </div>

      <div className="search-container">
        <span>⌕</span>

        <input
          type="text"
          placeholder="Search transaction, customer or merchant..."
          value={search}
          onChange={(event) => setSearch(event.target.value)}
        />
      </div>

      {loading ? (
        <div className="empty-state">Loading alerts...</div>
      ) : filteredAlerts.length === 0 ? (
        <div className="empty-state">
          No matching transactions found.
        </div>
      ) : (
        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>TRANSACTION</th>
                <th>CUSTOMER</th>
                <th>AMOUNT</th>
                <th>STEP</th>
                <th>MODEL SCORE</th>
              </tr>
            </thead>

            <tbody>
              {filteredAlerts.map((alert) => {
                const score =
                  Number(alert.fraud_probability) * 100;

                return (
                  <tr
                    key={alert.transaction_id}
                    className={
                      selectedId === alert.transaction_id
                        ? "selected-row"
                        : ""
                    }
                    onClick={() =>
                      onSelect(alert.transaction_id)
                    }
                  >
                    <td>
                      <span className="transaction-id">
                        {alert.transaction_id}
                      </span>
                    </td>

                    <td className="muted-cell">
                      {alert.customer}
                    </td>

                    <td className="amount-cell">
                      {formatAmount(alert.amount)}
                    </td>

                    <td>{alert.step}</td>

                    <td>
                      <span
                        className={`risk-badge ${
                          score >= 80
                            ? "risk-high"
                            : "risk-medium"
                        }`}
                      >
                        {score.toFixed(1)}%
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      <div className="table-footer">
        <span>
          Showing model-flagged transactions from the test period.
        </span>
        <span>SELECT A ROW TO INVESTIGATE →</span>
      </div>
    </section>
  );
}