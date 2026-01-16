import { http } from "./http";

export async function validateMedicalRecord({
  appointment_id,
  confirmed_symptoms,
  diagnosis,
  medications,
  follow_up_instructions,
}: {
  appointment_id: number;
  confirmed_symptoms: string[];
  diagnosis: string;
  medications: string[];
  follow_up_instructions: string;
}) {
  const res = await http.post("/doctor/validate-record", {
    appointment_id,
    confirmed_symptoms,
    diagnosis,
    medications,
    follow_up_instructions,
  });
  return res.data;
}
