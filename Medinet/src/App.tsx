import React, { useState, useEffect } from "react";
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate,
  useLocation,
} from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import Navbar from "./components/Navbar";
import LandingPage from "./components/LandingPage";
import LoginPage from "./components/LoginPage";
import PatientDashboardSimple from "./components/PatientDashboardSimple";
// import BookingCalendar from './components/BookingCalendar';
import DoctorDashboard from "./components/DoctorDashboard";
import { ConsultationPage } from "./components/ConsultationPage";
import { ProtectedRoute } from "./components/ProtectedRoute";

export type UserType = "patient" | "doctor" | null;

const AppContent: React.FC = () => {
  const location = useLocation();
  const [isDark, setIsDark] = useState(true);
  const [userType, setUserType] = useState<UserType>(null);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [authChecked, setAuthChecked] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    const storedUser = localStorage.getItem("userData");

    if (!token || !storedUser) {
      setAuthChecked(true);
      return;
    }

    try {
      const userData = JSON.parse(storedUser);

      if (userData.role === "patient") {
        setUserType("patient");
        setIsLoggedIn(true);
      } else if (userData.role === "doctor") {
        setUserType("doctor");
        setIsLoggedIn(true);
      }
    } catch {
      localStorage.clear();
    } finally {
      setAuthChecked(true);
    }
  }, []);

  const handleLogin = (type: UserType) => {
    setUserType(type);
    setIsLoggedIn(true);
  };

  const handleLogout = () => {
    localStorage.clear();
    setUserType(null);
    setIsLoggedIn(false);
  };

  if (!authChecked) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        Loading...
      </div>
    );
  }

  // Don't show navbar on dashboard pages for cleaner experience
  const showNavbar =
    !location.pathname.includes("dashboard") &&
    !location.pathname.includes("booking") &&
    !location.pathname.includes("consultation");

  return (
    <div className={isDark ? "dark" : ""}>
      <div className="min-h-screen bg-white dark:bg-slate-900 text-gray-900 dark:text-white transition-colors duration-300">
        {showNavbar && <Navbar isDark={isDark} setIsDark={setIsDark} />}

        <AnimatePresence mode="wait">
          <Routes>
            <Route
              path="/"
              element={
                isLoggedIn ? (
                  userType === "patient" ? (
                    <Navigate to="/patient-dashboard" replace />
                  ) : userType === "doctor" ? (
                    <Navigate to="/doctor-dashboard" replace />
                  ) : (
                    <LandingPage />
                  )
                ) : (
                  <LandingPage />
                )
              }
            />
            <Route
              path="/patient-login"
              element={
                !isLoggedIn ? (
                  <LoginPage onLogin={handleLogin} userType="patient" />
                ) : userType === "patient" ? (
                  <Navigate to="/patient-dashboard" replace />
                ) : (
                  <Navigate to="/" replace />
                )
              }
            />
            <Route
              path="/doctor-login"
              element={
                !isLoggedIn ? (
                  <LoginPage onLogin={handleLogin} userType="doctor" />
                ) : userType === "doctor" ? (
                  <Navigate to="/doctor-dashboard" replace />
                ) : (
                  <Navigate to="/" replace />
                )
              }
            />
            <Route
              path="/patient-dashboard"
              element={
                isLoggedIn && userType === "patient" ? (
                  <ProtectedRoute role="patient">
                    <PatientDashboardSimple
                      onLogout={handleLogout}
                      isDark={isDark}
                      setIsDark={setIsDark}
                    />
                  </ProtectedRoute>
                ) : (
                  <Navigate to="/patient-login" replace />
                )
              }
            />
            <Route
              path="/booking"
              element={
                isLoggedIn && userType === "patient" ? (
                  {
                    /* BookingCalendar disabled for chat-only booking */
                  }
                ) : (
                  <Navigate to="/patient-login" replace />
                )
              }
            />
            <Route
              path="/doctor-dashboard"
              element={
                isLoggedIn && userType === "doctor" ? (
                  <ProtectedRoute role="doctor">
                    <DoctorDashboard
                      onLogout={handleLogout}
                      isDark={isDark}
                      setIsDark={setIsDark}
                    />
                  </ProtectedRoute>
                ) : (
                  <Navigate to="/doctor-login" replace />
                )
              }
            />
            <Route
              path="/consultation"
              element={
                isLoggedIn && userType === "patient" ? (
                  <ProtectedRoute role="patient">
                    <ConsultationPage
                      patientId={
                        JSON.parse(localStorage.getItem("userData") || "{}")
                          .patient_id || ""
                      }
                      patientName={
                        JSON.parse(localStorage.getItem("userData") || "{}")
                          .name || "Patient"
                      }
                      isDark={isDark}
                      setIsDark={setIsDark}
                      onLogout={handleLogout}
                    />
                  </ProtectedRoute>
                ) : (
                  <Navigate to="/patient-login" replace />
                )
              }
            />
          </Routes>
        </AnimatePresence>

        <footer className="bg-white/50 dark:bg-slate-800/50 backdrop-blur-sm border-t border-gray-200 dark:border-slate-700/50 p-4 text-center text-sm text-gray-600 dark:text-gray-400">
          <div className="max-w-4xl mx-auto flex flex-col sm:flex-row justify-between items-center">
            <p className="mb-2 sm:mb-0">
              Made with ❤️ by your AI Health Companion
            </p>
            <div className="flex space-x-4">
              <a
                href="#"
                className="hover:text-blue-500 dark:hover:text-blue-400 transition-colors"
              >
                Terms
              </a>
              <a
                href="#"
                className="hover:text-blue-500 dark:hover:text-blue-400 transition-colors"
              >
                Privacy
              </a>
              <a
                href="#"
                className="hover:text-blue-500 dark:hover:text-blue-400 transition-colors"
              >
                Contact
              </a>
            </div>
          </div>
        </footer>
      </div>
    </div>
  );
};

function App() {
  return (
    <Router>
      <AppContent />
    </Router>
  );
}

export default App;
