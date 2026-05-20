import React from "react";
import { Route, Routes, Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import DashboardLayout from "../Layout/DashboardLayout";
import WerkOverview from "../pages/Dashboard/WerkOverview";
import LineMachines from "../pages/Dashboard/LineMachines";
import MaintenancePlanner from "../pages/Dashboard/MaintenancePlanner";
import AlarmEvents from "../pages/Dashboard/AlarmEvents";
import Reports from "../pages/Dashboard/Reports";
import ModelsKI from "../pages/Dashboard/ModelsKI";
import DataSources from "../pages/Dashboard/DataSources";
import UserRoles from "../pages/Dashboard/UserRoles";
import HardwareConfiguration from "../pages/Dashboard/HardwareConfiguration";
import SystemAudit from "../pages/Dashboard/SystemAudit";
import DataConfiguration from "../pages/Dashboard/DataConfiguration";
import MQTT from "../pages/Dashboard/MQTT";
import Login from "../pages/Login";

// Guard: redirect to /login if not authenticated
const PrivateRoute = ({ children }) => {
  const { token, loading } = useAuth();
  if (loading) return <div className="min-h-screen flex items-center justify-center text-gray-500">Laden...</div>;
  return token ? children : <Navigate to="/login" replace />;
};

const AppRoutes = () => {
  return (
    <Routes>
      {/* Public routes */}
      <Route path="/login" element={<Login />} />

      {/* Root redirect */}
      <Route path="/" element={<Navigate to="/dashboard" replace />} />

      {/* Protected Dashboard routes */}
      <Route
        path="/dashboard"
        element={
          <PrivateRoute>
            <DashboardLayout />
          </PrivateRoute>
        }
      >
        <Route index element={<WerkOverview />} />
        <Route path="linien-maschinen" element={<LineMachines />} />
        <Route path="wartungsplaner" element={<MaintenancePlanner />} />
        <Route path="alarme-events" element={<AlarmEvents />} />
        <Route path="berichte" element={<Reports />} />
        <Route path="modelle-ki" element={<ModelsKI />} />
        <Route path="datenquellen" element={<DataSources />} />
        <Route path="benutzer-rollen" element={<UserRoles />} />
        <Route path="hardware-konfiguration" element={<HardwareConfiguration />} />
        <Route path="system-audit" element={<SystemAudit />} />
        <Route path="datenkonfiguration" element={<DataConfiguration />} />
        <Route path="mqtt" element={<MQTT />} />
      </Route>

      {/* Fallback */}
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
};

export default AppRoutes;
