import { http } from "./http";

export async function fetchMyAppointments() {
  const res = await http.get("/appointments");
  return res.data;
}
