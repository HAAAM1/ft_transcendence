import axios from "axios";
import { client } from "./client/client.gen";

export const api = axios.create({
  baseURL: client.getConfig().baseUrl,
  withCredentials: true,
});
