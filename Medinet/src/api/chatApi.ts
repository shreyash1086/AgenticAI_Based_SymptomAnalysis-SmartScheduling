import axios from "axios";
import apiClient from "../utils/apiClient";

const API_BASE = "http://127.0.0.1:8000";

function getAuthHeader() {
  const token = localStorage.getItem("access_token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export interface ChatRequest {
  message: string;
  session_id?: string;
}

export interface ChatResponse {
  success: boolean;
  data: {
    session_id: string;
    conversation_completed: boolean;
    completion_reason: string | null;
    appointment_created: boolean;
    reflection?: any;
    diagnosis?: any;
    appointment?: any;
    patient_message?: string;
    follow_up_questions?: string[];
  };
}

// export async function sendChatMessage(
//   payload: ChatRequest
// ): Promise<ChatResponse> {
//   const res = await axios.post(`${API_BASE}/chat`, payload, {
//     headers: getAuthHeader(),
//   });
//   return res.data;
// }

export const sendChatMessage = async (
  message: string,
  sessionId?: string
) => {
  const token = localStorage.getItem("access_token");

  return axios.post(
    `${API_BASE}/chat`,
    {
      message,
      session_id: sessionId ?? null,
    },
    {
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json",
      },
    }
  );
};