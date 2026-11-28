function ReportsSkeleton() {
  return (
    <div
      className="reports-skeleton"
      role="status"
      aria-label="Loading indexed reports"
    >
      <div
        className="reports-summary"
        aria-hidden="true"
      >
        {[1, 2].map((item) => (
          <div className="summary-card" key={item}>
            <div className="skeleton skeleton-label" />
            <div className="skeleton skeleton-value" />
          </div>
        ))}
      </div>

      <div
        className="skeleton-table"
        aria-hidden="true"
      >
        {[1, 2, 3, 4].map((item) => (
          <div className="skeleton-row" key={item}>
            <div className="skeleton" />
            <div className="skeleton" />
            <div className="skeleton" />
            <div className="skeleton" />
          </div>
        ))}
      </div>
    </div>
  );
}

export default ReportsSkeleton;