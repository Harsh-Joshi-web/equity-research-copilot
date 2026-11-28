function LoadingSpinner({
  message = "Loading...",
  small = false,
}) {
  return (
    <span
      className={`loading-spinner ${
        small ? "loading-spinner-small" : ""
      }`}
    >
      <span
        className="spinner-icon"
        aria-hidden="true"
      />

      <span>{message}</span>
    </span>
  );
}

export default LoadingSpinner;