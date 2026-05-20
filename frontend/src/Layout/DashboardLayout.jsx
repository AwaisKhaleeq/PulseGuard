import React, { useState, useRef, useEffect } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { FaBars, FaBell, FaTimes, FaCogs, FaExclamationTriangle, FaTicketAlt } from "react-icons/fa";
import DashboardSidebar from "../Components/DashboardSidebar";
import { BsFillPlusSquareFill } from "react-icons/bs";
import { IoSearchSharp } from "react-icons/io5";
import { MdLogout, MdManageAccounts, MdSettings } from "react-icons/md";
import { DashboardNavigation } from "../assets/ConstantData";
import { useAuth } from "../context/AuthContext";
import TicketModal from "../Components/TicketModal";
import { getMachines, getAlarms, getTickets } from "../services/api";

const DashboardLayout = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [showProfilePopup, setShowProfilePopup] = useState(false);
  const [isTicketModalOpen, setIsTicketModalOpen] = useState(false);
  const [isSearchOpen, setIsSearchOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState([]);
  const [isSearching, setIsSearching] = useState(false);
  
  const popupRef = useRef(null);
  const searchContainerRef = useRef(null);
  
  const { logout, user } = useAuth();
  const navigate = useNavigate();

  // Close popup when clicking outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (popupRef.current && !popupRef.current.contains(event.target)) {
        // Check if the click is not on the profile image
        if (!event.target.closest(".profile-image")) {
          setShowProfilePopup(false);
        }
      }
    };

    document.addEventListener("mousedown", handleClickOutside);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, []);

  // Global Search Logic
  useEffect(() => {
    const fetchSearchResults = async () => {
      if (!searchQuery.trim()) {
        setSearchResults([]);
        setIsSearching(false);
        return;
      }
      
      setIsSearching(true);
      
      try {
        const [machinesRes, alarmsRes, ticketsRes] = await Promise.all([
          getMachines(),
          getAlarms(),
          getTickets()
        ]);
        
        const q = searchQuery.toLowerCase();
        const results = [];
        
        if (machinesRes) {
          machinesRes.forEach(m => {
            if (m.name.toLowerCase().includes(q)) {
              results.push({ type: "machine", id: m.id, title: m.name, subtitle: m.location || "Standort unbekannt" });
            }
          });
        }
        
        if (alarmsRes) {
          alarmsRes.forEach(a => {
            if (a.message.toLowerCase().includes(q) || (a.machine_name && a.machine_name.toLowerCase().includes(q))) {
              results.push({ type: "alarm", id: a.id, title: a.message, subtitle: a.machine_name || "Alarm" });
            }
          });
        }
        
        if (ticketsRes) {
          ticketsRes.forEach(t => {
            if (t.title.toLowerCase().includes(q) || (t.description && t.description.toLowerCase().includes(q))) {
              results.push({ type: "ticket", id: t.id, title: t.title, subtitle: `Ticket #${t.id}` });
            }
          });
        }
        
        setSearchResults(results.slice(0, 8));
      } catch (err) {
        console.error("Search error:", err);
      } finally {
        setIsSearching(false);
      }
    };

    const delayDebounceFn = setTimeout(() => {
      fetchSearchResults();
    }, 300);

    return () => clearTimeout(delayDebounceFn);
  }, [searchQuery]);

  // Close search when clicking outside
  useEffect(() => {
    const handleSearchClickOutside = (event) => {
      if (searchContainerRef.current && !searchContainerRef.current.contains(event.target)) {
        setIsSearchOpen(false);
        setSearchQuery("");
      }
    };
    document.addEventListener("mousedown", handleSearchClickOutside);
    return () => document.removeEventListener("mousedown", handleSearchClickOutside);
  }, []);

  return (
    <div className="flex flex-col h-screen">
      <div className="flex flex-1 relative">
        {/* 🔹 Sidebar (Large screen: visible, <lg: drawer) */}
        <aside
          className={`
            bg-[var(--side-bar-color)] text-white 
            transition-transform duration-300 
            fixed lg:static top-0 left-0 h-full z-40 
            w-[70%] sm:w-[60%] lg:w-[21%] 
            ${isOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"}
          `}
        >
          <DashboardSidebar setIsOpen={setIsOpen} />
        </aside>

        {/* 🔹 Overlay for mobile/tablet */}
        {isOpen && (
          <div
            className="fixed inset-0 bg-black bg-opacity-50 z-30 lg:hidden"
            onClick={() => setIsOpen(false)}
          ></div>
        )}

        {/* 🔹 Content Area */}
        <main className="flex-1 bg-gray-100 lg:overflow-hidden overflow-y-auto p-2">
          <div className="w-full relative">
            <div className="w-full flex justify-end items-center gap-3 px-5">
              {isSearchOpen ? (
                <div ref={searchContainerRef} className="relative z-50">
                  <div className="flex items-center bg-white rounded-full px-3 py-1 border border-blue-500 shadow-sm transition-all w-[260px]">
                    <IoSearchSharp className="text-gray-400 mr-2 text-lg" />
                    <input
                      type="text"
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      placeholder="Suchen nach Maschinen, Alarme..."
                      className="outline-none text-sm w-full bg-transparent"
                      autoFocus
                    />
                    <FaTimes 
                      className="text-gray-400 cursor-pointer ml-2 text-sm hover:text-red-500" 
                      onClick={() => {
                        setIsSearchOpen(false);
                        setSearchQuery("");
                      }} 
                    />
                  </div>
                  
                  {/* Dropdown Results */}
                  {searchQuery.trim() !== "" && (
                    <div className="absolute top-full right-0 w-[300px] bg-white border border-gray-200 shadow-2xl rounded-xl overflow-hidden mt-2 max-h-[400px] overflow-y-auto">
                      {isSearching ? (
                        <div className="p-4 text-center text-sm text-gray-500 flex items-center justify-center gap-2">
                          <div className="w-4 h-4 border-2 border-blue-600 border-t-transparent rounded-full animate-spin"></div>
                          Suchen...
                        </div>
                      ) : searchResults.length === 0 ? (
                        <div className="p-4 text-center text-sm text-gray-500">Keine Ergebnisse gefunden.</div>
                      ) : (
                        <ul className="py-2">
                          {searchResults.map((result, idx) => (
                            <li 
                              key={idx}
                              onClick={() => {
                                setIsSearchOpen(false);
                                setSearchQuery("");
                                if (result.type === "machine") navigate("/dashboard/linien-maschinen");
                                else if (result.type === "alarm") navigate("/dashboard/alarme-events");
                                else if (result.type === "ticket") navigate("/dashboard/wartungsplaner");
                              }}
                              className="px-4 py-3 hover:bg-gray-50 cursor-pointer border-b border-gray-100 last:border-none flex items-center gap-3 transition-colors"
                            >
                              <div className={`p-2 rounded-full ${
                                result.type === 'machine' ? 'bg-indigo-100 text-indigo-600' :
                                result.type === 'alarm' ? 'bg-red-100 text-red-600' :
                                'bg-emerald-100 text-emerald-600'
                              }`}>
                                {result.type === 'machine' && <FaCogs size={14} />}
                                {result.type === 'alarm' && <FaExclamationTriangle size={14} />}
                                {result.type === 'ticket' && <FaTicketAlt size={14} />}
                              </div>
                              <div className="flex flex-col overflow-hidden">
                                <span className="text-sm font-semibold text-gray-800 truncate">{result.title}</span>
                                <span className="text-xs text-gray-500 truncate">{result.subtitle}</span>
                              </div>
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>
                  )}
                </div>
              ) : (
                <IoSearchSharp 
                  className="text-2xl text-[#4A4B4B] cursor-pointer hover:text-blue-600 transition" 
                  onClick={() => setIsSearchOpen(true)}
                  title="Suchen"
                />
              )}
              
              <FaBell 
                className="text-2xl text-[#4A4B4B] cursor-pointer hover:text-blue-600 transition" 
                onClick={() => navigate("/dashboard/alarme-events")}
                title="Alarme & Events"
              />
              
              <BsFillPlusSquareFill 
                className="text-2xl text-[#4A4B4B] cursor-pointer hover:text-blue-600 transition" 
                onClick={() => setIsTicketModalOpen(true)}
                title="Ticket erstellen"
              />
              
              <div
                className="h-[50px] w-[50px] rounded-full overflow-hidden cursor-pointer profile-image border-2 border-transparent hover:border-blue-600 transition"
                onClick={() => setShowProfilePopup(!showProfilePopup)}
              >
                <img
                  src="/assets/images/dashboard/profile.jpg"
                  className="h-[100%] w-[100%] object-cover"
                  alt="Profile"
                />
              </div>
            </div>
          </div>

          {/* Profile Popup */}
          {showProfilePopup && (
            <div
              ref={popupRef}
              className="fixed top-15 right-2 bg-white shadow-xl z-50 w-[300px] overflow-hidden border border-gray-200 flex flex-col justify-center items-center"
            >
              {/* User Info */}
              <div className="p-4 w-full">
                <div className="w-full flex flex-col justify-center items-center gap-3">
                  <div className="h-15 w-15 rounded-full overflow-hidden">
                    <img
                      src="/assets/images/dashboard/profile.jpg"
                      className="h-full w-full object-cover"
                      alt="Profile"
                    />
                  </div>
                  <div className="flex flex-col justify-center items-center">
                  <p className="text-[16px] text-[#007BFF]">Hallo, {user?.role || "Admin"}</p>
                    <p className="font-[400] text-xl text-[var(--black-color)]">
                      {user?.email || "Kevin Lehmann"}
                    </p>
                  </div>
                  <button
                    onClick={() => { logout(); navigate("/login"); }}
                    className="w-[95%] py-1.5 bg-[#007BFF] text-white rounded-full text-[14px] flex items-center justify-center gap-2 hover:bg-blue-600 transition"
                  >
                    <MdLogout />
                    Abmelden
                  </button>
                </div>
              </div>

              {/* Menu Options */}
              <ul className="py-2 w-full flex flex-col justify-center items-center gap-4">
                {DashboardNavigation.map((item, index) => (
                  <li key={index}>
                    <NavLink
                      to={item.url}
                      className={({ isActive }) =>
                        `text-[var(--black-color)] font-[${
                          isActive ? 700 : 400
                        }]`
                      }
                    >
                      {item.text}
                    </NavLink>
                  </li>
                ))}
              </ul>
            </div>
          )}
          <Outlet />
        </main>

        {/* 🔹 Floating Menu Button (<lg only) */}
        <button
          className="lg:hidden fixed bottom-5 right-5 z-50 bg-blue-600 text-white p-3 rounded-full shadow-lg"
          onClick={() => setIsOpen(!isOpen)}
        >
          <FaBars size={20} />
        </button>
      </div>

      {/* 🔹 Global Ticket Modal */}
      <TicketModal 
        isOpen={isTicketModalOpen} 
        onClose={() => setIsTicketModalOpen(false)} 
        onSuccess={(ticket) => console.log("New ticket created from header:", ticket)}
      />
    </div>
  );
};

export default DashboardLayout;
