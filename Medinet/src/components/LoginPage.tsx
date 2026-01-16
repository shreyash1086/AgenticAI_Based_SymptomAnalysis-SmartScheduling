import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { patientAPI, doctorAPI } from "../utils/api";

interface LoginPageProps {
  userType?: "patient" | "doctor";
  onLogin?: (type: "patient" | "doctor") => void;
}

const LoginPage: React.FC<LoginPageProps> = ({
  userType: defaultUserType,
  onLogin,
}) => {
  const navigate = useNavigate();
  const [isSignup, setIsSignup] = useState(false);
  const [userType, setUserType] = useState<"patient" | "doctor">(
    defaultUserType || "patient"
  );

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [specialty, setSpecialty] = useState("");
  const [experienceYears, setExperienceYears] = useState("");
  const [messages, setMessages] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setMessages([]);

    try {
      let response;

      if (userType === "patient") {
        response = isSignup
          ? await patientAPI.signup({
              email,
              password,
              full_name: name,
              phone: phone || undefined,
            })
          : await patientAPI.signin({ email, password });
      } else {
        response = isSignup
          ? await doctorAPI.signup({
              email,
              password,
              full_name: name,
              specialty,
              phone: phone || undefined,
              experience_years: experienceYears
                ? parseInt(experienceYears)
                : undefined,
            })
          : await doctorAPI.signin({ email, password });
      }

      const { access_token, user } = response.data;

      // ✅ STORE COMPLETE AUTH STATE
      localStorage.setItem("access_token", access_token);
      localStorage.setItem(
        "userData",
        JSON.stringify({
          role: userType,
          user_id: user?.id,
          name: user?.full_name,
          access_token,
        })
      );

      onLogin?.(userType);

      navigate(
        userType === "patient" ? "/patient-dashboard" : "/doctor-dashboard"
      );
    } catch (err: any) {
      if (err.response?.data?.message) {
        setMessages([err.response.data.message]);
      } else {
        setMessages(["Invalid email or password"]);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-gray-50 dark:bg-slate-900">
      <div className="w-full max-w-md p-8 bg-white/90 dark:bg-slate-800/50 rounded-2xl shadow-lg">
        <div className="flex mb-6 gap-2">
          <button
            onClick={() => setUserType("patient")}
            disabled={loading}
            className={`flex-1 py-2 rounded-md ${
              userType === "patient"
                ? "bg-blue-500 text-white"
                : "bg-gray-200 dark:bg-gray-700"
            }`}
          >
            Patient
          </button>
          <button
            onClick={() => setUserType("doctor")}
            disabled={loading}
            className={`flex-1 py-2 rounded-md ${
              userType === "doctor"
                ? "bg-green-500 text-white"
                : "bg-gray-200 dark:bg-gray-700"
            }`}
          >
            Doctor
          </button>
        </div>

        {messages.length > 0 && (
          <div className="mb-4 space-y-1">
            {messages.map((msg, i) => (
              <p key={i} className="text-center text-red-600 dark:text-red-400">
                {msg}
              </p>
            ))}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          {isSignup && (
            <input
              type="text"
              placeholder="Full Name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
              disabled={loading}
              className="w-full p-3 border rounded-lg dark:bg-slate-700"
            />
          )}

          <input
            type="email"
            placeholder="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            disabled={loading}
            className="w-full p-3 border rounded-lg dark:bg-slate-700"
          />

          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            disabled={loading}
            className="w-full p-3 border rounded-lg dark:bg-slate-700"
          />

          {isSignup && (
            <>
              <input
                type="tel"
                placeholder="Phone (optional)"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
                disabled={loading}
                className="w-full p-3 border rounded-lg dark:bg-slate-700"
              />

              {userType === "doctor" && (
                <>
                  <input
                    type="text"
                    placeholder="Specialty"
                    value={specialty}
                    onChange={(e) => setSpecialty(e.target.value)}
                    required
                    disabled={loading}
                    className="w-full p-3 border rounded-lg dark:bg-slate-700"
                  />

                  <input
                    type="number"
                    placeholder="Years of Experience"
                    value={experienceYears}
                    onChange={(e) => setExperienceYears(e.target.value)}
                    min="0"
                    max="70"
                    disabled={loading}
                    className="w-full p-3 border rounded-lg dark:bg-slate-700"
                  />
                </>
              )}
            </>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full py-3 bg-blue-500 text-white rounded-lg"
          >
            {loading ? "Processing..." : isSignup ? "Sign Up" : "Sign In"}
          </button>
        </form>

        <div className="mt-4 text-center">
          <button
            onClick={() => setIsSignup(!isSignup)}
            disabled={loading}
            className="text-sm text-gray-600 dark:text-gray-400 hover:underline"
          >
            {isSignup
              ? "Already have an account? Sign In"
              : "Don't have an account? Sign Up"}
          </button>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;
