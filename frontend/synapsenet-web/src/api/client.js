import axios from "axios";

const baseURL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
console.log("VITE_API_URL =", import.meta.env.VITE_API_URL);

export const api = axios.create({
  baseURL,
  timeout: 10_000,
});

export function getApiErrorMessage(err) {
  if (axios.isAxiosError(err)) {
    const status = err.response?.status;
    const detail = (err.response?.data)?.detail ?? err.message;
    return `API ${status ?? "error"}: ${detail}`;
  }
  return "Unknown error";
}
