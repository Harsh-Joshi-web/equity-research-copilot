
import api from "./api";

export const getReports = async () => {
  const response = await api.get("/reports");

  return response.data;
};

export const uploadReport = async (
  file,
  company,
  fiscalYear
) => {
  const formData = new FormData();

  formData.append("file", file);
  formData.append("company", company);
  formData.append("fiscal_year", String(fiscalYear));

  const response = await api.post(
    "/reports",
    formData,
    {
      timeout: 300000,
    }
  );

  return response.data;
};
