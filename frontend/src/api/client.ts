import axios from "axios";

const client = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "/api/v1/",
  headers: {
    "Content-Type": "application/json",
  },
});

client.interceptors.request.use((config) => {
  const tenant = localStorage.getItem("tenant_slug") || "demo";
  config.headers["X-Tenant-ID"] = tenant;
  // Let the browser set multipart boundary; a bare "multipart/form-data" breaks uploads.
  if (config.data instanceof FormData) {
    delete config.headers["Content-Type"];
  }
  return config;
});

export default client;
