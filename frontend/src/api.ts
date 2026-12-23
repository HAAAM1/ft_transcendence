import axios from "axios";
import { client } from "./client/client.gen";

export const api = axios.create({
  baseURL: client.getConfig().baseUrl,
  withCredentials: true,
});

export function errorDetail(error: unknown)
{
  if (axios.isAxiosError(error))
  {
    error = error.response?.data;
  }
  if (!error || typeof error !== "object" || !("detail" in error))
  {
    return;
  }
  if (typeof error.detail === "string")
  {
    return error.detail;
  }
  // FastAPI returns field validation errors as a list.
  if (Array.isArray(error.detail) && error.detail.some(issue => issue?.loc?.at(-1) === "email"))
  {
    return "Invalid email";
  }
}
