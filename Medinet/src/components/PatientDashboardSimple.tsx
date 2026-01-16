import React from 'react';
import { motion } from 'framer-motion';
import { LogOut, Activity, Clock, User } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import ThemeToggle from './ThemeToggle';
import { useEffect, useState } from "react";
import { fetchMyAppointments } from "../api/appointmentsApi";
import { uploadFinalReport } from "../api/postConsultationApi";
import { fetchVerifiedRecords } from "../api/verifiedRecordsApi";



interface PatientDashboardProps {
  onLogout: () => void;
  isDark: boolean;
  setIsDark: (isDark: boolean) => void;
}

const PatientDashboardSimple: React.FC<PatientDashboardProps> = ({ onLogout, isDark, setIsDark }) => {
  const navigate = useNavigate();
  const userData = JSON.parse(localStorage.getItem('userData') || '{}');
  const patientName = userData.name || 'Patient';
  const [appointments, setAppointments] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [uploadingFor, setUploadingFor] = useState<number | null>(null);
  const [reportText, setReportText] = useState("");
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [uploadSuccess, setUploadSuccess] = useState<string | null>(null);
  const [records, setRecords] = useState<any[]>([]);
  const [recordsLoading, setRecordsLoading] = useState(false);
  const [recordsError, setRecordsError] = useState<string | null>(null);



  useEffect(() => {
    const loadAppointments = async () => {
      setLoading(true);
      try {
        const res = await fetchMyAppointments();
        setAppointments(res.data || []);
      } catch (err) {
        setError("Failed to load appointments");
      } finally {
        setLoading(false);
      }
    };

    loadAppointments();
  }, []);

  useEffect(() => {
    const loadRecords = async () => {
      setRecordsLoading(true);
      try {
        const res = await fetchVerifiedRecords();
        setRecords(res.data || []);
      } catch {
        setRecordsError("Failed to load medical records");
      } finally {
        setRecordsLoading(false);
      }
    };

    loadRecords();
  }, []);


  const handleUploadReport = async (appointmentId: number) => {
    setUploadError(null);
    setUploadSuccess(null);

    try {
      const sessionId = localStorage.getItem("lastSessionId");
      if (!sessionId) {
        setUploadError("No consultation session found.");
        return;
      }

      await uploadFinalReport(sessionId, appointmentId, reportText);

      setUploadSuccess("Report uploaded successfully.");
      setReportText("");
      setUploadingFor(null);
    } catch (err) {
      setUploadError("Failed to upload report.");
    }
  };



  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 dark:from-gray-900 dark:to-gray-800 p-6"
    >
      {/* Header */}
      <div className="max-w-6xl mx-auto mb-8">
        <div className="flex justify-between items-center bg-white/80 dark:bg-slate-800/50 backdrop-blur-sm rounded-2xl p-6 border border-gray-200 dark:border-slate-700/50 shadow-lg">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
              Welcome, {patientName}!
            </h1>
            <p className="text-gray-600 dark:text-gray-400 mt-1">
              Your AI-powered health dashboard
            </p>
          </div>
          <div className="flex items-center gap-4">
            <ThemeToggle isDark={isDark} setIsDark={setIsDark} />
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={onLogout}
              className="flex items-center gap-2 bg-red-500 hover:bg-red-600 text-white px-6 py-3 rounded-xl transition-colors shadow-lg"
            >
              <LogOut size={20} />
              Logout
            </motion.button>
          </div>
        </div>
      </div>

      <div className="max-w-6xl mx-auto">
        {/* Quick Actions */}
        <div className="grid md:grid-cols-2 gap-6 mb-8">
          {/* Start Consultation Card */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            whileHover={{ scale: 1.02 }}
            className="bg-white dark:bg-slate-800 rounded-2xl p-8 border border-gray-200 dark:border-slate-700 shadow-xl cursor-pointer"
            onClick={() => navigate("/consultation")}
          >
            <div className="flex items-start justify-between mb-4">
              <div className="w-16 h-16 bg-gradient-to-r from-green-500 to-emerald-600 rounded-2xl flex items-center justify-center shadow-lg shadow-green-500/30">
                <Activity size={32} className="text-white" />
              </div>
              <span className="px-3 py-1 bg-green-100 dark:bg-green-500/20 text-green-600 dark:text-green-400 rounded-full text-xs font-medium">
                AI Powered
              </span>
            </div>
            <h3 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
              Start Consultation
            </h3>
            <p className="text-gray-600 dark:text-gray-400 mb-6">
              Chat with our AI doctor for instant symptom analysis and
              preliminary diagnosis
            </p>
            <div className="flex items-center text-green-600 dark:text-green-400 font-medium">
              <span>Start Now</span>
              <svg
                className="w-5 h-5 ml-2"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M9 5l7 7-7 7"
                />
              </svg>
            </div>
          </motion.div>

          {/* Book Appointment Card removed. Book appointments via chat. */}
          {/* Booking card removed. Book appointments via chat only. */}

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="bg-white dark:bg-slate-800 rounded-2xl p-6 border border-gray-200 dark:border-slate-700 shadow-lg"
          >
            <div className="w-12 h-12 bg-orange-100 dark:bg-orange-500/20 rounded-xl flex items-center justify-center mb-4">
              <Clock
                size={24}
                className="text-orange-600 dark:text-orange-400"
              />
            </div>
            <h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
              24/7 Support
            </h4>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              AI assistant available anytime for health queries
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5 }}
            className="bg-white dark:bg-slate-800 rounded-2xl p-6 border border-gray-200 dark:border-slate-700 shadow-lg"
          >
            <div className="w-12 h-12 bg-green-100 dark:bg-green-500/20 rounded-xl flex items-center justify-center mb-4">
              <User size={24} className="text-green-600 dark:text-green-400" />
            </div>
            <h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
              Expert Doctors
            </h4>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Connect with qualified specialists for your condition
            </p>
          </motion.div>
        </div>

        {/* Appointments Section */}

        <div className="mt-6">
          <h2 className="text-lg font-semibold mb-3">My Appointments</h2>

          {loading && <p className="text-sm text-gray-500">Loading...</p>}

          {error && <p className="text-sm text-red-500">{error}</p>}

          {!loading && appointments.length === 0 && (
            <p className="text-sm text-gray-500">
              No appointments scheduled yet.
            </p>
          )}

          <div className="space-y-3">
            {appointments.map((appt) => (
              <div
                key={appt.id}
                className="p-4 border rounded-lg bg-white dark:bg-slate-800"
              >
                <p className="font-medium">{appt.specialty}</p>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  Doctor: {appt.doctor_name}
                </p>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  Time: {new Date(appt.appointment_time).toLocaleString()}
                </p>
                <p className="text-sm text-gray-500">Status: {appt.status}</p>
                <p className="text-sm text-blue-600">Queue Position: {appt.queue_position ?? 'N/A'}</p>
                {appt.status === "COMPLETED" && (
                  <div className="mt-4">
                    {uploadingFor === appt.id ? (
                      <>
                        <textarea
                          value={reportText}
                          onChange={(e) => setReportText(e.target.value)}
                          placeholder="Paste doctor's final report here..."
                          className="w-full p-2 border rounded-md text-sm dark:bg-slate-700"
                        />

                        <div className="flex gap-2 mt-2">
                          <button
                            onClick={() => handleUploadReport(appt.id)}
                            className="px-3 py-1 bg-blue-500 text-white rounded-md text-sm"
                          >
                            Upload Report
                          </button>

                          <button
                            onClick={() => setUploadingFor(null)}
                            className="px-3 py-1 bg-gray-300 dark:bg-gray-600 rounded-md text-sm"
                          >
                            Cancel
                          </button>
                        </div>

                        {uploadError && (
                          <p className="text-sm text-red-500 mt-1">
                            {uploadError}
                          </p>
                        )}
                      </>
                    ) : (
                      <button
                        onClick={() => setUploadingFor(appt.id)}
                        className="text-sm text-blue-600 dark:text-blue-400 mt-2"
                      >
                        Upload Doctor Report
                      </button>
                    )}
                  </div>
                )}

                {uploadSuccess && (
                  <p className="text-sm text-green-600 mt-2">{uploadSuccess}</p>
                )}
              </div>
            ))}
          </div>
        </div>

        <div className="mt-8">
          <h2 className="text-lg font-semibold mb-3">
            Verified Medical Records
          </h2>

          {recordsLoading && (
            <p className="text-sm text-gray-500">Loading records...</p>
          )}

          {recordsError && (
            <p className="text-sm text-red-500">{recordsError}</p>
          )}

          {!recordsLoading && records.length === 0 && (
            <p className="text-sm text-gray-500">
              No verified medical records available yet.
            </p>
          )}

          <div className="space-y-4">
            {records.map((record) => (
              <div
                key={record.id}
                className="p-4 border rounded-xl bg-white dark:bg-slate-800"
              >
                <p className="font-semibold text-gray-900 dark:text-white">
                  Diagnosis: {record.diagnosis}
                </p>

                {record.confirmed_symptoms?.length > 0 && (
                  <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                    Symptoms: {record.confirmed_symptoms.join(", ")}
                  </p>
                )}

                {record.medications?.length > 0 && (
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    Medications: {record.medications.join(", ")}
                  </p>
                )}

                {record.follow_up_instructions && (
                  <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                    Follow-up: {record.follow_up_instructions}
                  </p>
                )}

                <p className="text-xs text-gray-500 mt-2">
                  Verified on {new Date(record.created_at).toLocaleDateString()}
                </p>
              </div>
            ))}
          </div>
        </div>

        {/* Important Notice */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
          className="mt-8 bg-yellow-50 dark:bg-yellow-900/20 border border-yellow-200 dark:border-yellow-800 rounded-2xl p-6"
        >
          <div className="flex items-start gap-3">
            <svg
              className="w-6 h-6 text-yellow-600 dark:text-yellow-400 flex-shrink-0 mt-0.5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
              />
            </svg>
            <div>
              <h4 className="font-semibold text-yellow-800 dark:text-yellow-200 mb-1">
                ⚠️ Important Disclaimer
              </h4>
              <p className="text-sm text-yellow-700 dark:text-yellow-300">
                This AI system provides preliminary guidance only and does NOT
                replace professional medical advice. Always consult qualified
                healthcare professionals for accurate diagnosis and treatment.
              </p>
            </div>
          </div>
        </motion.div>
      </div>
    </motion.div>
  );
};

export default PatientDashboardSimple;
