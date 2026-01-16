import React from 'react';
import { MedicalChat } from './MedicalChat.js';
import ThemeToggle from './ThemeToggle.js';
import { LogOut } from 'lucide-react';

interface ConsultationPageProps {
  patientId: string;
  patientName?: string;
  isDark: boolean;
  setIsDark: (dark: boolean) => void;
  onLogout: () => void;
}

export const ConsultationPage: React.FC<ConsultationPageProps> = ({
  patientId,
  patientName,
  isDark,
  setIsDark,
  onLogout,
}) => {


  return (
    <div className={`min-h-screen flex flex-col ${isDark ? 'dark' : ''}`}>
      <div className="flex-1 flex flex-col bg-white dark:bg-gray-900">
        {/* Top Bar */}
        <div className="flex items-center justify-end px-4 py-3 border-b border-gray-200 dark:border-gray-700">
          <ThemeToggle isDark={isDark} setIsDark={setIsDark} />
          <button
            onClick={onLogout}
            className="flex items-center gap-2 px-4 py-2 rounded-lg bg-red-600 text-white hover:bg-red-700 transition text-sm"
          >
            <LogOut className="w-4 h-4" />
            Logout
          </button>
        </div>

        {/* Chat is always visible */}
        <MedicalChat
          patientId={patientId}
          patientName={patientName}
          onSessionEnd={() => {}}
        />
      </div>
    </div>
  );
};
