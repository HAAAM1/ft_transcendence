import axios from "axios";
import { client } from "./client/client.gen";

export const api = axios.create({
  baseURL: client.getConfig().baseUrl,
  withCredentials: true,
});

export function errorDetail(error: unknown)
{
  if (error && typeof error === "object" && "detail" in error && typeof error.detail === "string")
  {
    return error.detail;
  }
}
