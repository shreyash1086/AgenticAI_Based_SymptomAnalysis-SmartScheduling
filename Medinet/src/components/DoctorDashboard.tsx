import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Users,
  Calendar,
  Clock,
  AlertCircle,
  User,
  Phone,
  Mail,
  Filter,
  Search,
  ToggleLeft,
  ToggleRight,
  LogOut,
} from "lucide-react";
import { v4 as uuidv4 } from "uuid";

import ThemeToggle from "./ThemeToggle";

import {
  fetchDoctorAppointments,
  updateAppointmentStatus,
} from "../api/doctorAppointmentsApi";
import { validateMedicalRecord } from "../api/doctorRecordsApi";

interface Patient {
  id: string;
  name: string;
  age: number;
  symptoms: string[];
  severity: "Mild" | "Moderate" | "Severe";
  appointmentTime: string;
  contact: string;
  predictedCondition: string;
}

interface DoctorDashboardProps {
  onLogout: () => void;
  isDark: boolean;
  setIsDark: (isDark: boolean) => void;
}

const DoctorDashboard: React.FC<DoctorDashboardProps> = ({
  onLogout,
  isDark,
  setIsDark,
}) => {
  const [activeTab, setActiveTab] = useState<"patients" | "calendar">(
    "patients"
  );
  const [searchTerm, setSearchTerm] = useState("");
  const [filterSeverity, setFilterSeverity] = useState<string>("all");
  const [isAvailable, setIsAvailable] = useState(true);

  const [appointments, setAppointments] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionLoading, setActionLoading] = useState<number | null>(null);
  const [validationForm, setValidationForm] = useState<any>({});
  const [validationLoading, setValidationLoading] = useState<number | null>(
    null
  );
  const [validationSuccess, setValidationSuccess] = useState<number | null>(
    null
  );
  const [validationError, setValidationError] = useState<string | null>(null);
  const handleValidationChange = (id: number, field: string, value: any) => {
    setValidationForm((prev: any) => ({
      ...prev,
      [id]: {
        ...prev[id],
        [field]: value,
      },
    }));
  };

  const handleValidateRecord = async (appt: any) => {
    setValidationLoading(appt.id);
    setValidationError(null);
    setValidationSuccess(null);
    try {
      const form = validationForm[appt.id] || {};
      if (!form.confirmed_symptoms || !form.diagnosis) {
        setValidationError("Symptoms and diagnosis are required.");
        setValidationLoading(null);
        return;
      }
      await validateMedicalRecord({
        appointment_id: appt.id,
        confirmed_symptoms: form.confirmed_symptoms
          .split(",")
          .map((s: string) => s.trim()),
        diagnosis: form.diagnosis,
        medications: form.medications
          ? form.medications.split(",").map((m: string) => m.trim())
          : [],
        follow_up_instructions: form.follow_up_instructions || "",
      });
      setValidationSuccess(appt.id);
      setValidationForm((prev: any) => ({ ...prev, [appt.id]: {} }));
    } catch (err) {
      setValidationError("Failed to validate record.");
    } finally {
      setValidationLoading(null);
    }
  };

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        const data = await fetchDoctorAppointments();
        setAppointments(data);
        setError(null);
      } catch (err) {
        setError("Failed to load appointments");
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  const handleStatusUpdate = async (id: number, status: string) => {
    setActionLoading(id);
    try {
      await updateAppointmentStatus(id, status);
      setAppointments((prev) =>
        prev.map((a) => (a.id === id ? { ...a, status } : a))
      );
    } catch (err) {
      alert("Failed to update status");
    } finally {
      setActionLoading(null);
    }
  };

  // Sort by queue_position ASC
  const sortedAppointments = [...appointments].sort(
    (a, b) => (a.queue_position ?? 0) - (b.queue_position ?? 0)
  );
  const filteredAppointments = sortedAppointments.filter((appt) => {
    const matchesSearch = (appt.patient_name || "")
      .toLowerCase()
      .includes(searchTerm.toLowerCase());
    const matchesSeverity =
      filterSeverity === "all" || (appt.severity || "") === filterSeverity;
    return matchesSearch && matchesSeverity;
  });

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case "Mild":
        return "text-green-400 bg-green-500/20";
      case "Moderate":
        return "text-yellow-400 bg-yellow-500/20";
      case "Severe":
        return "text-red-400 bg-red-500/20";
      default:
        return "text-gray-400 bg-gray-500/20";
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="min-h-screen bg-gray-50 dark:bg-slate-900 p-4 pb-20"
    >
      {/* Header */}
      <div className="max-w-7xl mx-auto mb-6">
        <div className="bg-white/80 dark:bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-gray-200 dark:border-slate-700/50">
          <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
            <div>
              <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
                Doctor Dashboard
              </h1>
              <p className="text-gray-600 dark:text-gray-400">
                Welcome back, Dr. Sarah Wilson
              </p>
            </div>

            <div className="flex items-center gap-4">
              {/* Availability Toggle */}
              <div className="flex items-center gap-3 bg-gray-100 dark:bg-slate-700/50 rounded-lg p-3">
                <span className="text-sm text-gray-600 dark:text-gray-400">
                  Availability:
                </span>
                <motion.button
                  whileTap={{ scale: 0.95 }}
                  onClick={() => setIsAvailable(!isAvailable)}
                  className="flex items-center gap-2"
                >
                  {isAvailable ? (
                    <ToggleRight
                      className="text-green-500 dark:text-green-400"
                      size={24}
                    />
                  ) : (
                    <ToggleLeft
                      className="text-gray-500 dark:text-gray-400"
                      size={24}
                    />
                  )}
                  <span
                    className={`text-sm font-medium ${
                      isAvailable
                        ? "text-green-600 dark:text-green-400"
                        : "text-gray-600 dark:text-gray-400"
                    }`}
                  >
                    {isAvailable ? "Available" : "Unavailable"}
                  </span>
                </motion.button>
              </div>

              <div className="flex items-center">
                <ThemeToggle isDark={isDark} setIsDark={setIsDark} />
              </div>

              <motion.button
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={onLogout}
                className="flex items-center gap-2 bg-red-500 hover:bg-red-600 px-4 py-2 rounded-lg transition-colors"
              >
                <LogOut size={18} />
                Logout
              </motion.button>
            </div>
          </div>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="max-w-7xl mx-auto mb-8 grid grid-cols-1 md:grid-cols-3 gap-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-white/80 dark:bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-gray-200 dark:border-slate-700/50"
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 dark:text-gray-400 text-sm">
                Today's Patients
              </p>
              <p className="text-2xl font-bold text-gray-900 dark:text-white">
                8
              </p>
            </div>
            <div className="bg-blue-100 dark:bg-blue-500/20 p-3 rounded-lg">
              <Users className="text-blue-600 dark:text-blue-400" size={24} />
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="bg-white/80 dark:bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-gray-200 dark:border-slate-700/50"
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 dark:text-gray-400 text-sm">
                Pending Appointments
              </p>
              <p className="text-2xl font-bold text-gray-900 dark:text-white">
                12
              </p>
            </div>
            <div className="bg-yellow-100 dark:bg-yellow-500/20 p-3 rounded-lg">
              <Calendar
                className="text-yellow-600 dark:text-yellow-400"
                size={24}
              />
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="bg-white/80 dark:bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-gray-200 dark:border-slate-700/50"
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 dark:text-gray-400 text-sm">
                Critical Cases
              </p>
              <p className="text-2xl font-bold text-gray-900 dark:text-white">
                2
              </p>
            </div>
            <div className="bg-red-100 dark:bg-red-500/20 p-3 rounded-lg">
              <AlertCircle
                className="text-red-600 dark:text-red-400"
                size={24}
              />
            </div>
          </div>
        </motion.div>
      </div>

      {/* Navigation Tabs */}
      <div className="max-w-7xl mx-auto mb-6">
        <div className="flex bg-white/80 dark:bg-slate-800/50 backdrop-blur-sm rounded-xl p-2 border border-gray-200 dark:border-slate-700/50 w-fit">
          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={() => setActiveTab("patients")}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-all duration-300 ${
              activeTab === "patients"
                ? "bg-blue-500 text-white shadow-lg shadow-blue-500/25"
                : "text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white"
            }`}
          >
            <Users size={18} />
            Patients
          </motion.button>
          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={() => setActiveTab("calendar")}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-all duration-300 ${
              activeTab === "calendar"
                ? "bg-blue-500 text-white shadow-lg shadow-blue-500/25"
                : "text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white"
            }`}
          >
            <Calendar size={18} />
            Calendar
          </motion.button>
        </div>
      </div>

      {/* Content Area */}
      <div className="max-w-7xl mx-auto">
        <AnimatePresence mode="wait">
          {activeTab === "patients" && (
            <motion.div
              key="patients"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
            >
              {/* Filters */}
              <div className="bg-white/80 dark:bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-gray-200 dark:border-slate-700/50 mb-6">
                <div className="flex flex-col md:flex-row gap-4">
                  <div className="relative flex-1">
                    <Search
                      className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-500 dark:text-gray-400"
                      size={18}
                    />
                    <input
                      type="text"
                      placeholder="Search patients..."
                      value={searchTerm}
                      onChange={(e) => setSearchTerm(e.target.value)}
                      className="w-full bg-gray-100 dark:bg-slate-700/50 border border-gray-300 dark:border-slate-600/50 rounded-lg pl-10 pr-4 py-2 text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400 focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20"
                    />
                  </div>
                  <div className="flex items-center gap-2">
                    <Filter
                      className="text-gray-500 dark:text-gray-400"
                      size={18}
                    />
                    <select
                      value={filterSeverity}
                      onChange={(e) => setFilterSeverity(e.target.value)}
                      className="bg-gray-100 dark:bg-slate-700/50 border border-gray-300 dark:border-slate-600/50 rounded-lg px-3 py-2 text-gray-900 dark:text-white focus:outline-none focus:border-blue-500"
                    >
                      <option value="all">All Severities</option>
                      <option value="Mild">Mild</option>
                      <option value="Moderate">Moderate</option>
                      <option value="Severe">Severe</option>
                    </select>
                  </div>
                </div>
              </div>

              {/* Appointment Cards (real data) */}
              {loading ? (
                <div className="text-center py-8 text-gray-500">
                  Loading appointments...
                </div>
              ) : error ? (
                <div className="text-center py-8 text-red-500">{error}</div>
              ) : (
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  <AnimatePresence>
                    {filteredAppointments.map((appt, index) => (
                      <motion.div
                        key={appt.id}
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: -20 }}
                        transition={{ delay: index * 0.1 }}
                        whileHover={{ y: -5 }}
                        className="bg-white/80 dark:bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-gray-200 dark:border-slate-700/50 hover:border-gray-300 dark:hover:border-slate-600/50 transition-all duration-300 shadow-lg hover:shadow-xl"
                      >
                        <div className="flex items-start justify-between mb-4">
                          <div className="flex items-center gap-3">
                            <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-green-500 rounded-full flex items-center justify-center">
                              <User size={20} className="text-white" />
                            </div>
                            <div>
                              <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
                                {appt.patient_name ||
                                  `Patient #${appt.patient_id}`}
                              </h3>
                              <p className="text-gray-600 dark:text-gray-400 text-sm">
                                Appointment ID: {appt.id}
                              </p>
                              <p className="text-blue-600 dark:text-blue-400 text-xs font-semibold">
                                Queue #: {appt.queue_position ?? "N/A"}
                              </p>
                            </div>
                          </div>
                          <span
                            className={`px-3 py-1 rounded-full text-xs font-medium ${getSeverityColor(
                              appt.severity || ""
                            )}`}
                          >
                            {appt.severity || "N/A"}
                          </span>
                        </div>

                        {/* Patient Summary Section (read-only) */}
                        <div className="space-y-3">
                          {/* Pre-Consultation AI Summary (read-only) */}
                          <div className="mt-2 p-4 bg-blue-50 dark:bg-blue-900/20 rounded-xl border border-blue-200 dark:border-blue-700">
                            <h4 className="font-semibold text-blue-800 dark:text-blue-200 mb-2">
                              Pre-Consultation AI Summary
                            </h4>
                            <div className="text-sm text-gray-700 dark:text-gray-200">
                              <div><strong>Symptoms:</strong> {appt.ai_summary?.symptoms?.join(', ') || appt.symptoms?.join(', ') || 'N/A'}</div>
                              <div><strong>Severity:</strong> {appt.ai_summary?.severity || appt.severity || 'N/A'}</div>
                              <div><strong>AI Notes:</strong> {appt.ai_summary?.notes || appt.ai_notes || 'N/A'}</div>
                              {appt.ai_summary?.recommended_specialty || appt.recommended_specialty || appt.specialty ? (
                                <div><strong>Recommended Specialty:</strong> {appt.ai_summary?.recommended_specialty || appt.recommended_specialty || appt.specialty}</div>
                              ) : null}
                            </div>
                          </div>
                          <div className="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400">
                            <Clock size={16} />
                            <span>{appt.appointment_time}</span>
                          </div>
                          <div className="flex gap-2 mt-2">
                            <motion.button
                              whileHover={{ scale: 1.05 }}
                              whileTap={{ scale: 0.95 }}
                              className="px-3 py-1 bg-green-100 dark:bg-green-500/20 text-green-600 dark:text-green-400 rounded-lg hover:bg-green-200 dark:hover:bg-green-500/30 transition-colors text-xs font-semibold"
                              disabled={
                                appt.status === "completed" ||
                                actionLoading === appt.id
                              }
                              onClick={() =>
                                handleStatusUpdate(appt.id, "completed")
                              }
                            >
                              {actionLoading === appt.id
                                ? "Updating..."
                                : "Mark as Completed"}
                            </motion.button>
                            <motion.button
                              whileHover={{ scale: 1.05 }}
                              whileTap={{ scale: 0.95 }}
                              className="px-3 py-1 bg-red-100 dark:bg-red-500/20 text-red-600 dark:text-red-400 rounded-lg hover:bg-red-200 dark:hover:bg-red-500/30 transition-colors text-xs font-semibold"
                              disabled={
                                appt.status === "cancelled" ||
                                actionLoading === appt.id
                              }
                              onClick={() =>
                                handleStatusUpdate(appt.id, "cancelled")
                              }
                            >
                              {actionLoading === appt.id
                                ? "Updating..."
                                : "Cancel"}
                            </motion.button>
                          </div>
                          <div className="text-xs text-gray-500 mt-1">
                            Status: {appt.status}
                          </div>

                          {/* Doctor Validation UI for completed appointments */}
                          {appt.status === "completed" && (
                            <div className="mt-4 p-4 bg-blue-50 dark:bg-slate-700/30 rounded-lg border border-blue-200 dark:border-slate-600">
                              <h4 className="font-semibold text-blue-700 dark:text-blue-200 mb-2 text-sm">
                                Doctor Validation (Medical History)
                              </h4>
                              <div className="flex flex-col gap-2">
                                <input
                                  type="text"
                                  placeholder="Confirmed Symptoms (comma separated)"
                                  className="px-3 py-2 rounded border border-gray-300 dark:bg-slate-800 dark:text-white"
                                  value={
                                    validationForm[appt.id]
                                      ?.confirmed_symptoms || ""
                                  }
                                  onChange={(e) =>
                                    handleValidationChange(
                                      appt.id,
                                      "confirmed_symptoms",
                                      e.target.value
                                    )
                                  }
                                />
                                <input
                                  type="text"
                                  placeholder="Diagnosis"
                                  className="px-3 py-2 rounded border border-gray-300 dark:bg-slate-800 dark:text-white"
                                  value={
                                    validationForm[appt.id]?.diagnosis || ""
                                  }
                                  onChange={(e) =>
                                    handleValidationChange(
                                      appt.id,
                                      "diagnosis",
                                      e.target.value
                                    )
                                  }
                                />
                                <input
                                  type="text"
                                  placeholder="Medications (comma separated)"
                                  className="px-3 py-2 rounded border border-gray-300 dark:bg-slate-800 dark:text-white"
                                  value={
                                    validationForm[appt.id]?.medications || ""
                                  }
                                  onChange={(e) =>
                                    handleValidationChange(
                                      appt.id,
                                      "medications",
                                      e.target.value
                                    )
                                  }
                                />
                                <input
                                  type="text"
                                  placeholder="Follow-up Instructions"
                                  className="px-3 py-2 rounded border border-gray-300 dark:bg-slate-800 dark:text-white"
                                  value={
                                    validationForm[appt.id]
                                      ?.follow_up_instructions || ""
                                  }
                                  onChange={(e) =>
                                    handleValidationChange(
                                      appt.id,
                                      "follow_up_instructions",
                                      e.target.value
                                    )
                                  }
                                />
                                <button
                                  className="mt-2 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-60"
                                  disabled={validationLoading === appt.id}
                                  onClick={() => handleValidateRecord(appt)}
                                >
                                  {validationLoading === appt.id
                                    ? "Validating..."
                                    : "Validate & Save"}
                                </button>
                                {validationSuccess === appt.id && (
                                  <div className="text-green-600 text-xs mt-1">
                                    Record validated and saved!
                                  </div>
                                )}
                                {validationError && (
                                  <div className="text-red-600 text-xs mt-1">
                                    {validationError}
                                  </div>
                                )}
                              </div>
                            </div>
                          )}
                        </div>
                      </motion.div>
                    ))}
                  </AnimatePresence>
                </div>
              )}
            </motion.div>
          )}

          {activeTab === "calendar" && (
            <motion.div
              key="calendar"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="bg-white/80 dark:bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-gray-200 dark:border-slate-700/50"
            >
              <div className="text-center py-12">
                <Calendar
                  size={64}
                  className="mx-auto mb-4 text-gray-500 dark:text-gray-400"
                />
                <h3 className="text-xl font-semibold mb-2 text-gray-900 dark:text-white">
                  Calendar View
                </h3>
                <p className="text-gray-600 dark:text-gray-400">
                  Calendar integration coming soon
                </p>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </motion.div>
  );
};

export default DoctorDashboard;
