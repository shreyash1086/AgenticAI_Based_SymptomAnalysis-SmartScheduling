import { useState } from "react";
import { sendChatMessage } from "../api/chatApi";

export interface ChatMessage {
  sender: "user" | "ai";
  text: string;
}

export const useMedicalChat = () => {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [completionReason, setCompletionReason] = useState<string | null>(null);
  const [appointment, setAppointment] = useState<any>(null);
  const [diagnosis, setDiagnosis] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const sendMessage = async (text: string) => {
    if (!text.trim()) return;

    // 1️⃣ Add user message
    setMessages((prev) => [...prev, { sender: "user", text }]);
    setIsLoading(true);
    setError(null);

    try {
      const res = await sendChatMessage(text, sessionId);

      // 2️⃣ Save session_id (first message)
      if (!sessionId && res.session_id) {
        setSessionId(res.session_id);
      }

      // 3️⃣ Handle follow-up flow
      if (res.planner?.next_action === "ask_followup") {
        res.reflection.follow_up_questions.forEach((q: string) => {
          setMessages((prev) => [...prev, { sender: "ai", text: q }]);
        });
      }

      // 4️⃣ Handle normal AI message (future-proof)
      else if (res.message) {
        setMessages((prev) => [...prev, { sender: "ai", text: res.message }]);
      }

      // 5️⃣ Completion flags
      setCompletionReason(res.completion_reason || null);

      if (res.appointment_created) {
        setAppointment(res.appointment || true);
      }

      if (res.diagnosis) {
        setDiagnosis(res.diagnosis);
      }
    } catch (err: any) {
      console.error("Chat error:", err);
      setError("Failed to send message");
    } finally {
      setIsLoading(false);
    }
  };

  const endSession = () => {
    setSessionId(null);
    setMessages([]);
    setAppointment(null);
    setDiagnosis(null);
    setCompletionReason(null);
    setError(null);
  };

  return {
    state: {
      sessionId,
      isConnected: true, // HTTP chat is always "connected"
      isLoading,
      messages,
      diagnosis,
      appointment,
      error,
      completionReason,
    },
    sendMessage,
    endSession,
  };
};
