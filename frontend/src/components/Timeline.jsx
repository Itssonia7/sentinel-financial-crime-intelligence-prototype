function formatAmount(value) {
  return Number(value).toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  });
}

export default function Timeline({
  events,
  selectedTransactionId
}) {
  if (!events?.length) {
    return (
      <div className="empty-state">
        No timeline events available.
      </div>
    );
  }

  return (
    <div className="timeline">
      {events.map((event, index) => {
        const isSelected =
          event.transaction_id === selectedTransactionId;

        return (
          <div
            className={`timeline-event ${
              isSelected ? "current-event" : ""
            }`}
            key={event.transaction_id}
          >
            <div className="timeline-marker">
              <span />
            </div>

            <div className="timeline-content">
              <div className="timeline-top">
                <span className="timeline-step">
                  STEP {event.step}
                </span>

                <span
                  className={`position-badge position-${event.position}`}
                >
                  {event.position.replace("_", " ")}
                </span>
              </div>

              <div className="timeline-event-title">
                {isSelected
                  ? "Selected transaction"
                  : event.transaction_id}
              </div>

              <div className="timeline-description">
                {event.customer} → {event.merchant}
              </div>

              <div className="timeline-bottom">
                <span>{formatAmount(event.amount)}</span>
                <span>
                  {event.category.replace("es_", "").replaceAll("_", " ")}
                </span>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}