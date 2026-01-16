import React, { useEffect, useRef, useState } from "react";
import { Loader2, AlertCircle } from "lucide-react";
import { MessageBubble } from "./MessageBubble";
import { PatientInput } from "./PatientInput";
import { v4 as uuidv4 } from "uuid";
import type { ChatMessage } from "../types";
import { DiagnosisPanel } from "./DiagnosisPanel";
import { BookingConfirmation } from "./BookingConfirmation";
import { sendChatMessage } from "../api/chatApi";

interface MedicalChatProps {
  patientId: string;
  patientName?: string;
  onSessionEnd?: () => void;
}

export const MedicalChat: React.FC<MedicalChatProps> = ({
  patientId,
  patientName,
  onSessionEnd,
}) => {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<
    { sender: "user" | "ai"; text: string }[]
  >([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [diagnosis, setDiagnosis] = useState<any>(null);
  const [appointment, setAppointment] = useState<any>(null);
  const [conversationCompleted, setConversationCompleted] = useState(false);
  const [doctorOptions, setDoctorOptions] = useState<any[]>([]);

  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const handleSendMessage = async (text: string) => {
    if (!text.trim() || loading) return;

    // 1️⃣ Push user message immediately
    setMessages((prev) => [...prev, { sender: "user", text }]);

    setLoading(true);
    setError(null);

    try {
      // 2️⃣ Call backend chat API
      const response = await sendChatMessage(text, sessionId ?? undefined);

      const data = response.data?.data;

      if (!data) {
        throw new Error("Invalid response from server");
      }

      // 3️⃣ Save session_id (FIRST response only)
      if (!sessionId && data.session_id) {
        setSessionId(data.session_id);
      }

      // Helper to avoid echoing user prompt
      const addAIMessages = (msgs: string[]) => {
        setMessages((prev) => {
          // Don't add any AI message that matches the last user message
          const lastUserMsg = prev.length > 0 ? prev[prev.length - 1].text : "";
          return [
            ...prev,
            ...msgs
              .filter((m) => m && m !== lastUserMsg)
              .map((m) => ({ sender: "ai" as const, text: m })),
          ];
        });
      };

      // 4️⃣ Push assistant main message (if any)
      if (data.message) {
        addAIMessages([data.message]);
      }

      // 5️⃣ Push follow-up questions (VERY IMPORTANT)
      if (data.reflection?.follow_up_questions?.length) {
        addAIMessages(data.reflection.follow_up_questions);
      }

      if (data.patient_message) {
        addAIMessages([data.patient_message]);
      }

      // 6️⃣ Diagnosis panel
      if (data.diagnosis) {
        setDiagnosis(data.diagnosis);
      }

      // 7️⃣ Appointment booking
      if (data.appointment_created && data.appointment) {
        setAppointment(data.appointment);
      }

      // 8️⃣ Doctor options for chat-based booking
      if (data.doctor_options && Array.isArray(data.doctor_options)) {
        setDoctorOptions(data.doctor_options);
      } else {
        setDoctorOptions([]);
      }

      // 9️⃣ Show queue position in confirmation
      if (data.queue_position) {
        setMessages((prev) => [
          ...prev,
          {
            sender: "ai",
            text: `Your appointment is confirmed.\nYou are #${data.queue_position} in the queue.`,
          },
        ]);
      }
      // 10️⃣ Conversation finished
      if (data.conversation_completed) {
        setConversationCompleted(true);
        onSessionEnd?.();
      }
      // Book appointment from chat
      const handleBookDoctor = async (doctor: any) => {
        if (!doctor || !sessionId) return;
        setLoading(true);
        setError(null);
        try {
          const response = await fetch("/chat/book-appointment", {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            },
            body: JSON.stringify({
              doctor_id: doctor.doctor_id,
              session_id: sessionId,
            }),
          });
          if (!response.ok) throw new Error("Booking failed");
          const data = await response.json();
          setAppointment(data);
          setDoctorOptions([]);
          setMessages((prev) => [
            ...prev,
            { sender: "ai", text: `Appointment booked with ${doctor.name}` },
          ]);
        } catch (err) {
          setError("Failed to book appointment.");
        } finally {
          setLoading(false);
        }
      };
    } catch (err) {
      console.error("Chat error:", err);
      setError("Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full bg-white dark:bg-gray-900">
      {/* Header */}
      <div className="px-4 py-3 border-b border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800">
        <h2 className="text-sm font-medium text-gray-700 dark:text-gray-300">
          AI Medical Consultation
        </h2>
      </div>

      {/* Error */}
      {error && (
        <div className="mx-4 mt-4 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg flex gap-2">
          <AlertCircle className="w-5 h-5 text-red-600 dark:text-red-400" />
          <p className="text-sm text-red-800 dark:text-red-200">{error}</p>
        </div>
      )}

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-4 py-4 space-y-2">
        {messages.map((msg, idx) => {
          // Convert to ChatMessage shape for MessageBubble
          const chatMsg: ChatMessage = {
            id: idx.toString(),
            type: msg.sender === "user" ? "patient" : "ai",
            content: msg.text,
            timestamp: new Date(), // You may want to store actual timestamps
          };
          return <MessageBubble key={chatMsg.id} message={chatMsg} />;
        })}

        {/* Doctor Options Cards */}
        {doctorOptions.length > 0 && (
          <div className="my-4">
            <div className="font-semibold mb-2 text-blue-700">
              Select a doctor to book:
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {doctorOptions.map((doc: any) => (
                <div
                  key={doc.doctor_id}
                  className="border rounded-lg p-4 bg-blue-50 dark:bg-blue-900/20"
                >
                  <div className="font-bold text-lg mb-1">{doc.name}</div>
                  <div className="text-sm mb-1">Specialty: {doc.specialty}</div>
                  <div className="text-sm mb-1">Fees: ₹{doc.fees}</div>
                  <div className="text-sm mb-1">Location: {doc.location}</div>
                  <div className="text-sm mb-2">
                    Queue length: {doc.queue_length}
                  </div>
                  <button
                    className="px-3 py-1 bg-blue-600 text-white rounded hover:bg-blue-700"
                    onClick={() => handleBookDoctor(doc)}
                    disabled={loading}
                  >
                    {loading ? "Booking..." : "Book this doctor"}
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {loading && (
          <div className="flex gap-2 mt-2">
            <Loader2 className="w-4 h-4 animate-spin text-blue-600" />
            <span className="text-sm text-gray-500">
              AI Doctor is thinking...
            </span>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Diagnosis */}
      {diagnosis && (
        <div className="border-t border-gray-200 dark:border-gray-700 px-4 py-3 bg-gray-50 dark:bg-gray-800">
          <h3 className="font-semibold mb-2">🩺 AI Assessment</h3>
          <DiagnosisPanel diagnosis={diagnosis} />
        </div>
      )}

      {/* Appointment */}
      {appointment && (
        <div className="border-t border-gray-200 dark:border-gray-700 px-4 py-3 bg-gray-50 dark:bg-gray-800">
          <BookingConfirmation appointment={appointment} />
        </div>
      )}

      {/* Input */}
      {!conversationCompleted && (
        <PatientInput
          onSendMessage={handleSendMessage}
          onShareLocation={() => {}}
          isLoading={loading}
          isDisabled={loading}
        />
      )}
    </div>
  );
};
