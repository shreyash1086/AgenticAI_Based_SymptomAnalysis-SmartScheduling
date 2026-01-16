import { http } from "./http";

export const uploadFinalReport = async (
  sessionId: string,
  appointmentId: number,
  reportText: string
) => {
  return http.post(
    "/post-consultation/upload-report",
    {
      session_id: sessionId,
      appointment_id: appointmentId,
      report_text: reportText,
    }
  );
};
