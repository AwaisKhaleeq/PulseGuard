import React, { useState, useEffect, useCallback } from "react";
import { FaSearch, FaCheckDouble, FaDownload, FaSpinner } from "react-icons/fa";
import { getAlarms, bulkAcknowledgeAlarms } from "../../services/api";

// ── Toast helper ─────────────────────────────────────────────────────────────
const Toast = ({ msg, type, onClose }) => {
  useEffect(() => {
    const t = setTimeout(onClose, 3500);
    return () => clearTimeout(t);
  }, [onClose]);
  const colors =
    type === "success"
      ? "bg-green-600 text-white"
      : type === "error"
      ? "bg-red-600 text-white"
      : "bg-blue-600 text-white";
  return (
    <div
      className={`fixed bottom-6 right-6 z-50 px-5 py-3 rounded-lg shadow-lg text-sm font-medium flex items-center gap-2 ${colors}`}
    >
      {msg}
      <button onClick={onClose} className="ml-2 opacity-70 hover:opacity-100">✕</button>
    </div>
  );
};

// ── Severity badge ────────────────────────────────────────────────────────────
const SeverityBadge = ({ severity }) => {
  const map = {
    critical: "bg-red-100 text-red-700 border border-red-300",
    high: "bg-orange-100 text-orange-700 border border-orange-300",
    medium: "bg-yellow-100 text-yellow-700 border border-yellow-300",
    low: "bg-green-100 text-green-700 border border-green-300",
    Kritisch: "bg-red-100 text-red-700 border border-red-300",
    Hoch: "bg-orange-100 text-orange-700 border border-orange-300",
    Medium: "bg-yellow-100 text-yellow-700 border border-yellow-300",
  };
  return (
    <span
      className={`px-2 py-0.5 rounded text-xs font-semibold uppercase ${
        map[severity] || "bg-gray-100 text-gray-600"
      }`}
    >
      {severity}
    </span>
  );
};

// ── CSV export helper ─────────────────────────────────────────────────────────
const exportCSV = (alarms) => {
  const headers = ["ID", "Message", "Severity", "Machine ID", "Acknowledged", "Created At"];
  const rows = alarms.map((a) => [
    a.id,
    `"${(a.message || "").replace(/"/g, '""')}"`,
    a.severity,
    a.machine_id || "",
    a.acknowledged ? "Ja" : "Nein",
    a.created_at ? new Date(a.created_at).toLocaleString("de-DE") : "",
  ]);
  const csv = [headers.join(","), ...rows.map((r) => r.join(","))].join("\n");
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.setAttribute("download", `alarme_${new Date().toISOString().slice(0, 10)}.csv`);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
};

// ── Main Component ────────────────────────────────────────────────────────────
const AlarmEvents = () => {
  const [alarms, setAlarms] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [selectedIds, setSelectedIds] = useState([]);
  const [toast, setToast] = useState(null);
  const [acking, setAcking] = useState(false);

  const showToast = (msg, type = "info") => setToast({ msg, type });

  const fetchAlarms = useCallback(async () => {
    setLoading(true);
    try {
      const data = await getAlarms({ limit: 200 });
      setAlarms(data);
    } catch (err) {
      showToast("Fehler beim Laden der Alarme: " + err.message, "error");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAlarms();
  }, [fetchAlarms]);

  // ── Filtering ────────────────────────────────────────────────────────────────
  const filtered = alarms.filter((a) => {
    const q = search.toLowerCase();
    return (
      !q ||
      (a.message || "").toLowerCase().includes(q) ||
      (a.severity || "").toLowerCase().includes(q) ||
      String(a.id).includes(q)
    );
  });

  // ── Select all / deselect ────────────────────────────────────────────────────
  const allSelected =
    filtered.length > 0 && filtered.every((a) => selectedIds.includes(a.id));

  const toggleSelectAll = () =>
    allSelected
      ? setSelectedIds([])
      : setSelectedIds(filtered.map((a) => a.id));

  const toggleSelect = (id) =>
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );

  // ── Bulk acknowledge ─────────────────────────────────────────────────────────
  const handleBulkAck = async () => {
    if (selectedIds.length === 0) {
      showToast("Keine Alarme ausgewählt.", "error");
      return;
    }
    setAcking(true);
    try {
      await bulkAcknowledgeAlarms(selectedIds);
      showToast(`${selectedIds.length} Alarm(e) quittiert.`, "success");
      setSelectedIds([]);
      fetchAlarms();
    } catch (err) {
      showToast("Fehler: " + err.message, "error");
    } finally {
      setAcking(false);
    }
  };

  // ── CSV export ────────────────────────────────────────────────────────────────
  const handleExport = () => {
    if (filtered.length === 0) {
      showToast("Keine Daten zum Exportieren.", "error");
      return;
    }
    exportCSV(filtered);
    showToast("CSV-Export gestartet.", "success");
  };

  return (
    <div className="rounded-lg p-2 max-w-7xl mx-auto">
      {toast && (
        <Toast msg={toast.msg} type={toast.type} onClose={() => setToast(null)} />
      )}

      {/* Header */}
      <div className="flex flex-col gap-4 sm:gap-6 mb-6">
        <h1 className="text-xl sm:text-2xl md:text-3xl lg:text-4xl font-bold text-gray-800">
          Alarme &amp; Events
        </h1>

        {/* Actions */}
        <div className="flex flex-col lg:flex-row justify-between items-stretch gap-4 w-full">
          {/* Left Buttons */}
          <div className="flex flex-col sm:flex-row gap-3 w-full lg:w-1/2">
            <button
              id="bulk-ack-btn"
              onClick={handleBulkAck}
              disabled={acking || selectedIds.length === 0}
              className="bg-[#1976FB] hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed text-white font-medium py-2 px-4 text-sm w-full lg:w-auto flex justify-center items-center gap-2 rounded-md transition-colors"
            >
              {acking ? (
                <FaSpinner className="animate-spin" />
              ) : (
                <FaCheckDouble />
              )}
              Bulk Ack{selectedIds.length > 0 ? ` (${selectedIds.length})` : ""}
            </button>
            <button
              id="csv-export-btn"
              onClick={handleExport}
              className="bg-white hover:bg-gray-100 text-black border border-gray-300 font-medium py-2 px-4 text-sm w-full lg:w-auto flex justify-center items-center gap-2 rounded-md transition-colors"
            >
              <FaDownload />
              CSV Export
            </button>
          </div>

          {/* Search */}
          <div className="relative w-full lg:w-1/3">
            <input
              id="alarm-search"
              type="text"
              placeholder="Suchen..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="pl-10 pr-4 w-full py-2 border border-gray-300 rounded-md bg-white focus:outline-none focus:ring-2 focus:ring-blue-300 text-sm"
            />
            <FaSearch className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
          </div>
        </div>
      </div>

      {/* Stats bar */}
      <div className="flex gap-4 mb-4 text-sm text-gray-600">
        <span className="bg-gray-100 px-3 py-1 rounded-full">
          Gesamt: <strong>{alarms.length}</strong>
        </span>
        <span className="bg-yellow-100 text-yellow-700 px-3 py-1 rounded-full">
          Ausstehend:{" "}
          <strong>{alarms.filter((a) => !a.acknowledged).length}</strong>
        </span>
        <span className="bg-green-100 text-green-700 px-3 py-1 rounded-full">
          Quittiert:{" "}
          <strong>{alarms.filter((a) => a.acknowledged).length}</strong>
        </span>
      </div>

      {/* Table */}
      <div className="border border-gray-300 rounded-xl overflow-hidden">
        {loading ? (
          <div className="flex items-center justify-center py-16 text-gray-400 gap-3">
            <FaSpinner className="animate-spin text-2xl text-blue-400" />
            <span>Alarme werden geladen...</span>
          </div>
        ) : (
          <table className="w-full bg-white table-fixed text-sm">
            <thead className="bg-gray-100">
              <tr>
                <th className="w-10 px-3 py-3">
                  <input
                    type="checkbox"
                    checked={allSelected}
                    onChange={toggleSelectAll}
                    className="cursor-pointer w-4 h-4"
                    title="Alle auswählen"
                  />
                </th>
                <th className="px-4 py-3 text-left font-semibold text-gray-700">ID</th>
                <th className="px-4 py-3 text-left font-semibold text-gray-700">Nachricht</th>
                <th className="px-4 py-3 text-left font-semibold text-gray-700">Schwere</th>
                <th className="px-4 py-3 text-left font-semibold text-gray-700">Status</th>
                <th className="px-4 py-3 text-left font-semibold text-gray-700">Erstellt</th>
              </tr>
            </thead>
            <tbody>
              {filtered.length === 0 ? (
                <tr>
                  <td colSpan={6} className="text-center py-12 text-gray-400">
                    {search ? "Keine Ergebnisse gefunden." : "Keine Alarme vorhanden."}
                  </td>
                </tr>
              ) : (
                filtered.map((alarm) => (
                  <tr
                    key={alarm.id}
                    className={`border-t border-gray-200 hover:bg-blue-50 transition-colors ${
                      selectedIds.includes(alarm.id) ? "bg-blue-50" : ""
                    }`}
                  >
                    <td className="px-3 py-3 text-center">
                      <input
                        type="checkbox"
                        checked={selectedIds.includes(alarm.id)}
                        onChange={() => toggleSelect(alarm.id)}
                        className="cursor-pointer w-4 h-4"
                      />
                    </td>
                    <td className="px-4 py-3 text-gray-500 font-mono text-xs">
                      #{alarm.id}
                    </td>
                    <td className="px-4 py-3 text-gray-800 truncate max-w-xs" title={alarm.message}>
                      {alarm.message || "—"}
                    </td>
                    <td className="px-4 py-3">
                      <SeverityBadge severity={alarm.severity} />
                    </td>
                    <td className="px-4 py-3">
                      {alarm.acknowledged ? (
                        <span className="text-green-600 font-medium text-xs">✓ Quittiert</span>
                      ) : (
                        <span className="text-yellow-600 font-medium text-xs">● Ausstehend</span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-gray-500 text-xs">
                      {alarm.created_at
                        ? new Date(alarm.created_at).toLocaleString("de-DE")
                        : "—"}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};

export default AlarmEvents;
