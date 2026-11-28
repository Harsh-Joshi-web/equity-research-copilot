
import LoadingSpinner from "./LoadingSpinner";
import ReportsSkeleton from "./ReportsSkeleton";

function ReportsList({
  reportsData,
  isLoading,
  error,
  onRefresh,
}) {
  const reports = reportsData?.reports ?? [];

  return (
    <section
      className="reports-section"
      aria-busy={isLoading}
    >
      <div className="section-header">
        <h2>Indexed reports</h2>

        <button
          className="secondary-button"
          onClick={onRefresh}
          disabled={isLoading}
        >
          {isLoading ? (
            <LoadingSpinner
              message="Refreshing..."
              small
            />
          ) : (
            "Refresh Reports"
          )}
        </button>
      </div>

      {error && (
        <div className="error-message" role="alert">
          <strong>{error}</strong>

          {reportsData && (
            <p>
              Previously loaded reports are displayed
              and may not reflect the latest changes.
            </p>
          )}

          <button
            className="secondary-button"
            onClick={onRefresh}
            disabled={isLoading}
          >
            Try Again
          </button>
        </div>
      )}

      {isLoading && !reportsData && (
        <ReportsSkeleton />
      )}

      {reportsData && (
        <>
          <div className="reports-summary">
            <div className="summary-card">
              <span>Total indexed reports</span>
              <strong>
                {reportsData.total_reports}
              </strong>
            </div>

            <div className="summary-card">
              <span>Total indexed vectors</span>
              <strong>
                {reportsData.total_indexed_vectors}
              </strong>
            </div>
          </div>

          {reports.length === 0 ? (
            <div className="empty-state">
              <h3>No reports indexed yet</h3>

              <p>
                Upload your first annual report to
                start building your research
                knowledge base.
              </p>
            </div>
          ) : (
            <div className="table-container">
              <table className="reports-table">
                <thead>
                  <tr>
                    <th>Company</th>
                    <th>Fiscal year</th>
                    <th>Filename</th>
                    <th>Chunks</th>
                    <th>Status</th>
                  </tr>
                </thead>

                <tbody>
                  {reports.map((report) => (
                    <tr key={report.document_id}>
                      <td className="company-cell">
                        {report.company}
                      </td>

                      <td>{report.fiscal_year}</td>

                      <td className="filename-cell">
                        {report.filename}
                      </td>

                      <td>{report.total_chunks}</td>

                      <td>
                        <span className="report-status">
                          {report.status ?? "indexed"}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}
    </section>
  );
}

export default ReportsList;
