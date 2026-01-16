import { http } from "./http";

export async function fetchDoctorAppointments() {
  const res = await http.get("/doctor/appointments");
  return res.data;
}

export async function updateAppointmentStatus(appointmentId: number, status: string) {
  const res = await http.put(`/doctor/appointments/${appointmentId}/status`, null, {
    params: { status },
  });
  return res.data;
}
