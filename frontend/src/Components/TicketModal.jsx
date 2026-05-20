import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { FaTimes, FaSpinner } from "react-icons/fa";
import { createTicket, getMachines } from "../services/api";

const TicketModal = ({ isOpen, onClose, onSuccess }) => {
  const [machines, setMachines] = useState([]);
  const [form, setForm] = useState({
    title: "",
    description: "",
    machine_id: "",
    priority: "Medium",
    assignee: "",
    is_urgent: false,
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (isOpen) {
      getMachines()
        .then(setMachines)
        .catch(() => setMachines([]));
      setError("");
      setForm({
        title: "",
        description: "",
        machine_id: "",
        priority: "Medium",
        assignee: "",
        is_urgent: false,
      });
    }
  }, [isOpen]);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setForm((prev) => ({
      ...prev,
      [name]: type === "checkbox" ? checked : value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.title.trim()) {
      setError("Titel ist erforderlich.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const payload = {
        title: form.title,
        description: form.description || null,
        machine_id: form.machine_id || null,
        priority: form.priority || null,
        assignee: form.assignee || null,
        is_urgent: form.is_urgent,
        status: "open",
      };
      const ticket = await createTicket(payload);
      onSuccess && onSuccess(ticket);
      onClose();
    } catch (err) {
      setError(err.message || "Fehler beim Erstellen des Tickets.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <>
          {/* Overlay */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="fixed inset-0 bg-black/50 z-50 backdrop-blur-sm"
          />

          {/* Modal */}
          <motion.div
            initial={{ opacity: 0, scale: 0.95, y: -20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: -20 }}
            transition={{ duration: 0.2 }}
            className="fixed top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 z-50 w-full max-w-md"
          >
            <div className="bg-white rounded-2xl shadow-2xl overflow-hidden">
              {/* Header */}
              <div className="flex items-center justify-between px-6 py-4 bg-blue-600 text-white">
                <h2 className="text-lg font-semibold">🎫 Ticket erstellen</h2>
                <button
                  onClick={onClose}
                  className="hover:bg-blue-700 p-1 rounded-full transition"
                >
                  <FaTimes />
                </button>
              </div>

              {/* Form */}
              <form onSubmit={handleSubmit} className="px-6 py-5 space-y-4">
                {error && (
                  <div className="bg-red-50 border border-red-200 text-red-700 text-sm rounded-lg px-4 py-2">
                    {error}
                  </div>
                )}

                {/* Title */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Titel <span className="text-red-500">*</span>
                  </label>
                  <input
                    id="ticket-title"
                    name="title"
                    value={form.title}
                    onChange={handleChange}
                    placeholder="z.B. Überhitzung Pressmaschine 1"
                    className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"
                  />
                </div>

                {/* Description */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Beschreibung
                  </label>
                  <textarea
                    id="ticket-description"
                    name="description"
                    value={form.description}
                    onChange={handleChange}
                    rows={3}
                    placeholder="Detaillierte Problembeschreibung..."
                    className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400 resize-none"
                  />
                </div>

                {/* Machine */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Maschine
                  </label>
                  <select
                    id="ticket-machine"
                    name="machine_id"
                    value={form.machine_id}
                    onChange={handleChange}
                    className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400 bg-white"
                  >
                    <option value="">— Keine Maschine —</option>
                    {machines.map((m) => (
                      <option key={m.id} value={m.id}>
                        {m.name}
                      </option>
                    ))}
                  </select>
                </div>

                {/* Priority + Assignee */}
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Priorität
                    </label>
                    <select
                      id="ticket-priority"
                      name="priority"
                      value={form.priority}
                      onChange={handleChange}
                      className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400 bg-white"
                    >
                      <option value="Low">Niedrig</option>
                      <option value="Medium">Mittel</option>
                      <option value="High">Hoch</option>
                      <option value="Critical">Kritisch</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Zugewiesen an
                    </label>
                    <input
                      id="ticket-assignee"
                      name="assignee"
                      value={form.assignee}
                      onChange={handleChange}
                      placeholder="Name / E-Mail"
                      className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"
                    />
                  </div>
                </div>

                {/* Urgent */}
                <label className="flex items-center gap-2 cursor-pointer select-none">
                  <input
                    id="ticket-urgent"
                    type="checkbox"
                    name="is_urgent"
                    checked={form.is_urgent}
                    onChange={handleChange}
                    className="w-4 h-4 rounded text-blue-600"
                  />
                  <span className="text-sm text-gray-700">Dringend markieren</span>
                </label>

                {/* Actions */}
                <div className="flex gap-3 pt-2">
                  <button
                    type="button"
                    onClick={onClose}
                    className="flex-1 border border-gray-300 text-gray-700 py-2 rounded-lg text-sm hover:bg-gray-50 transition"
                  >
                    Abbrechen
                  </button>
                  <button
                    id="ticket-submit"
                    type="submit"
                    disabled={loading}
                    className="flex-1 bg-blue-600 hover:bg-blue-500 disabled:opacity-60 text-white py-2 rounded-lg text-sm font-medium transition flex items-center justify-center gap-2"
                  >
                    {loading ? <FaSpinner className="animate-spin" /> : null}
                    {loading ? "Wird erstellt..." : "Ticket erstellen"}
                  </button>
                </div>
              </form>
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
};

export default TicketModal;
