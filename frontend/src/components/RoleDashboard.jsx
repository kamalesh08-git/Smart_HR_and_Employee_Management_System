import { useState, useEffect, lazy, Suspense } from "react";
import "./RoleDashboard.css";
import api from "../api";
import Profile from "./Profile";
import CreateAccount from "./CreateAccount";
import ChangePassword from "./ChangePassword";
import Employees from "../pages/Employees";
import Departments from "../pages/Departments";
import Designations from "../pages/Designations";
import Attendance from "../pages/Attendance";
import LeaveRequests from "../pages/LeaveRequests";
import Payroll from "../pages/Payroll";
import Reports from "../pages/Reports";
import ApplyLeave from "../pages/ApplyLeave";
import Salary from "../pages/Salary";
import Payslips from "../pages/Payslips";
import Notifications from "../pages/Notifications";
import AuditLogs from "../pages/AuditLogs";

const Dashboard = lazy(() => import("../pages/dashboard"));

function RoleDashboard({ role, onLogout }) {
  const [activePage, setActivePage] = useState("Dashboard");
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    const fetchUnreadCount = async () => {
      const token = localStorage.getItem("accessToken");

      if (!token) return;

      try {
        const response = await api.get("/notifications/unread-count/", {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });

        setUnreadCount(response.data.unread_count || 0);
      } catch (error) {
        console.error("Unable to load unread notification count:", error);
      }
    };

    fetchUnreadCount();
  }, [activePage]);

  const menus = {
    Admin: [
      "Dashboard",
      "Users",
      "Employees",
      "Departments",
      "Designations",
      "Attendance",
      "Leave Requests",
      "Payroll",
      "Reports",
      "Notifications",
      "Audit Logs",
      "Profile",
      "Change Password",
    ],
    "HR Manager": [
      "Dashboard",
      "Employees",
      "Attendance",
      "Leave Requests",
      "Payroll",
      "Reports",
      "Notifications",
      "Profile",
      "Change Password",
    ],
    Employee: [
      "Dashboard",
      "My Profile",
      "My Attendance",
      "Apply Leave",
      "Salary",
      "Payslips",
      "Notifications",
      "Change Password",
    ],
  };

  return (
    <div className="role-dashboard">
      <aside className="sidebar">
        <h2>Smart HR</h2>
        <h3>{role}</h3>

        <button
          className="notification-bell"
          onClick={() => setActivePage("Notifications")}
          aria-label={`Notifications, ${unreadCount} unread`}
        >
          <span>🔔 Notifications</span>
          {unreadCount > 0 && (
            <span className="notification-badge">
              {unreadCount > 99 ? "99+" : unreadCount}
            </span>
          )}
        </button>

        {menus[role]?.map((item) => (
          <p
            key={item}
            onClick={() =>
              setActivePage(
                item === "My Profile" || item === "Profile"
                  ? "Profile"
                  : item === "Users" && role === "Admin"
                  ? "CreateAccount"
                  : item
              )
            }
          >
            {item}
          </p>
        ))}

        <p onClick={onLogout} style={{ cursor: "pointer" }}>
          Logout
        </p>
      </aside>

      <main className="role-content">
        {activePage === "Profile" ? (
          <Profile />
        ) : activePage === "Change Password" ? (
          <ChangePassword />
        ) : activePage === "CreateAccount" && role === "Admin" ? (
          <CreateAccount />
        ) : activePage === "Employees" ? (
          <Employees />
        ) : activePage === "Departments" ? (
          <Departments />
        ) : activePage === "Designations" ? (
          <Designations />
        ) : activePage === "Attendance" || activePage === "My Attendance" ? (
          <Attendance role={role} />
        ) : activePage === "Leave Requests" &&
          (role === "HR Manager" || role === "Admin") ? (
          <LeaveRequests />
        ) : activePage === "Payroll" &&
          (role === "HR Manager" || role === "Admin") ? (
          <Payroll />
        ) : activePage === "Reports" &&
          (role === "HR Manager" || role === "Admin") ? (
          <Reports />
        ) : activePage === "Apply Leave" && role === "Employee" ? (
          <ApplyLeave />
        ) : activePage === "Salary" && role === "Employee" ? (
          <Salary />
        ) : activePage === "Payslips" && role === "Employee" ? (
          <Payslips />
        ) : activePage === "Notifications" ? (
          <Notifications />
        ) : activePage === "Audit Logs" && role === "Admin" ? (
          <AuditLogs />
        ) : activePage === "Dashboard" ? (
          <Suspense fallback={<p>Loading dashboard...</p>}>
            <Dashboard role={role} />
          </Suspense>
        ) : (
          <>
            <h1>{activePage}</h1>
            <p>This section is not available yet.</p>
          </>
        )}
      </main>
    </div>
  );
}

export default RoleDashboard;