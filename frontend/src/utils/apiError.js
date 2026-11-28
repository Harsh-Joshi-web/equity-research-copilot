
export const getApiErrorMessage = (
  error,
  fallbackMessage = "Something went wrong.",
  isUpload = false
) => {
  if (
    error.code === "ECONNABORTED" ||
    error.code === "ETIMEDOUT"
  ) {
    return isUpload
      ? "The request timed out. Check indexed reports before uploading again."
      : "The request timed out. Please try again.";
  }

  if (!error.response) {
    return isUpload
      ? "Unable to confirm the upload. Check the backend connection and indexed reports before retrying."
      : "Unable to connect to the backend. Please check whether FastAPI is running.";
  }

  const status = error.response.status;
  const detail = error.response.data?.detail;

  if (status >= 500) {
    return "The server encountered an error. Please try again later.";
  }

  if (status === 413) {
    return "The selected PDF exceeds the maximum allowed file size.";
  }

  if (status === 429) {
    return "Too many requests. Please try again later.";
  }

  if (typeof detail === "string") {
    return detail;
  }

  if (Array.isArray(detail)) {
    return detail
      .map((item) => item.msg || "Invalid input")
      .join(", ");
  }

  return fallbackMessage;
};
