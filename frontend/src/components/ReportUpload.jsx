
import { useRef, useState } from "react";
import { uploadReport } from "../services/reportService";
import { getApiErrorMessage } from "../utils/apiError";
import LoadingSpinner from "./LoadingSpinner";

const MAX_FILE_SIZE = 20 * 1024 * 1024;

function ReportUpload({ onUploadSuccess }) {
  const [company, setCompany] = useState("");
  const [fiscalYear, setFiscalYear] = useState(
    new Date().getFullYear().toString()
  );
  const [file, setFile] = useState(null);

  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState("");
  const [uploadResult, setUploadResult] = useState(null);

  const fileInputRef = useRef(null);

  const handleFileChange = (event) => {
    const selectedFile = event.target.files?.[0] || null;

    setFile(selectedFile);
    setError("");
    setUploadResult(null);
  };

  const validateForm = () => {
    if (!company.trim()) {
      return "Company name is required.";
    }

    const year = Number(fiscalYear);

    if (
      !Number.isInteger(year) ||
      year < 1900 ||
      year > 2100
    ) {
      return "Enter a valid fiscal year between 1900 and 2100.";
    }

    if (!file) {
      return "Please select a PDF file.";
    }

    if (!file.name.toLowerCase().endsWith(".pdf")) {
      return "Only PDF files are allowed.";
    }

    if (file.type && file.type !== "application/pdf") {
      return "Invalid PDF file type.";
    }

    if (file.size === 0) {
      return "The selected PDF is empty.";
    }

    if (file.size > MAX_FILE_SIZE) {
      return "PDF size must not exceed 20 MB.";
    }

    return null;
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    if (isUploading) {
      return;
    }

    setError("");
    setUploadResult(null);

    const validationError = validateForm();

    if (validationError) {
      setError(validationError);
      return;
    }

    setIsUploading(true);

    let result;

    try {
      result = await uploadReport(
        file,
        company.trim(),
        Number(fiscalYear)
      );
    } 
    catch (err) {
    console.error("Report upload failed:", err);

    setError(
        getApiErrorMessage(
        err,
        "Unable to upload and index the report.",
        true
        )
    );

    return;
    } finally {
    setIsUploading(false);
    }

    setUploadResult(result);

    // Reset form after successful indexing
    setCompany("");
    setFile(null);

    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }

    // Notify the parent component
    onUploadSuccess?.(result);
  };

  return (
    <section className="report-upload">
      <h2>Upload annual report</h2>

      <p className="section-description">
        Add a financial report to your research knowledge base.
      </p>

      <form onSubmit={handleSubmit} noValidate>
        <div className="form-grid">
          <div className="form-group">
            <label htmlFor="company">Company name</label>

            <input
              id="company"
              type="text"
              value={company}
              onChange={(event) =>
                setCompany(event.target.value)
              }
              placeholder="Enter company name"
              disabled={isUploading}
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="fiscalYear">Fiscal year</label>

            <input
              id="fiscalYear"
              type="number"
              value={fiscalYear}
              onChange={(event) =>
                setFiscalYear(event.target.value)
              }
              min="1900"
              max="2100"
              disabled={isUploading}
              required
            />
          </div>
        </div>

        <div className="form-group file-upload">
          <label htmlFor="reportFile">
            Annual report PDF
          </label>

          <input
            id="reportFile"
            ref={fileInputRef}
            type="file"
            accept=".pdf,application/pdf"
            onChange={handleFileChange}
            disabled={isUploading}
            required
          />

          <small>Maximum file size: 20 MB</small>

          {file && (
            <p className="selected-file">
              Selected: {file.name}
              {" — "}
              {(file.size / 1024 / 1024).toFixed(2)} MB
            </p>
          )}
        </div>

        {error && (
          <div className="error-message" role="alert">
            {error}
          </div>
        )}

        <button
  className="upload-button"
  type="submit"
  disabled={isUploading}
  aria-busy={isUploading}
>
  {isUploading ? (
    <LoadingSpinner
      message="Uploading and indexing..."
      small
    />
  ) : (
    "Upload & Index Report"
  )}
</button>

{isUploading && (
  <div className="processing-panel" role="status">
    <strong>Processing your annual report</strong>

    <p>
      The server is extracting text, generating
      embeddings and updating the vector store.
      Large reports may take longer.
    </p>

    <div
      className="indeterminate-progress"
      aria-hidden="true"
    >
      <span />
    </div>
  </div>
)}

        {isUploading && (
          <p className="processing-message" role="status">
            Extracting text, generating embeddings and
            updating the vector store. Please wait.
          </p>
        )}
      </form>

      {uploadResult && (
        <div className="upload-success" role="status">
          <h3>Report indexed successfully</h3>

          <p>
            {uploadResult.company} — FY{" "}
            {uploadResult.fiscal_year}
          </p>

          <div className="result-grid">
            <div>
              <span>Extracted pages</span>
              <strong>
                {uploadResult.extracted_pages}
              </strong>
            </div>

            <div>
              <span>Generated chunks</span>
              <strong>
                {uploadResult.total_chunks}
              </strong>
            </div>

            <div>
              <span>Embedding dimensions</span>
              <strong>
                {uploadResult.embedding_dimension}
              </strong>
            </div>

            <div>
              <span>Total indexed vectors</span>
              <strong>
                {uploadResult.total_indexed_vectors}
              </strong>
            </div>
          </div>

          <p className="document-id">
            Document ID: {uploadResult.document_id}
          </p>
        </div>
      )}
    </section>
  );
}

export default ReportUpload;
