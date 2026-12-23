import { useState } from "react";
import "./RoleDashboard.css";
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

function RoleDashboard({ role, onLogout }) {
  const [activePage, setActivePage] = useState("Dashboard");

  const menus = {
  Admin: ["Dashboard", "Users", "Employees", "Departments", "Designations", "Attendance", "Leave Requests", "Payroll", "Reports", "Profile", "Change Password"],
  "HR Manager": ["Dashboard", "Employees", "Attendance", "Leave Requests", "Payroll", "Reports", "Profile", "Change Password"],

  Employee: ["Dashboard", "My Profile", "My Attendance", "Apply Leave", "Salary", "Payslips", "Change Password"]
};

  return (
    <div className="role-dashboard">
      <aside className="sidebar">
        <h2>Smart HR</h2>
        <h3>{role}</h3>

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
       <p
  onClick={onLogout}
  style={{ cursor: "pointer" }}
>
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
  ) : activePage === "Leave Requests" && (role === "HR Manager" || role === "Admin") ? (
    <LeaveRequests />  
  ) : activePage === "Payroll" && (role === "HR Manager" || role === "Admin") ? (
    <Payroll />
  ) : activePage === "Reports" && (role === "HR Manager" || role === "Admin") ? (
    <Reports />
  ) : activePage === "Apply Leave" && role === "Employee" ? (
    <ApplyLeave />
  ) : activePage === "Salary" && role === "Employee" ? (
    <Salary />  
  ) : activePage === "Payslips" && role === "Employee" ? (
    <Payslips /> 
  ) : activePage === "Dashboard" ? (
    <>
      <h1>{role} Dashboard</h1>
      <p>Welcome to Smart HR and Employee Management System</p>

      <div className="dashboard-cards">
        <div className="stat-card">
          <h3>Total Employees</h3>
          <h2>120</h2>
        </div>

        <div className="stat-card">
          <h3>Present Today</h3>
          <h2>105</h2>
        </div>

        <div className="stat-card">
          <h3>On Leave</h3>
          <h2>15</h2>
        </div>
      </div>
    </>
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
