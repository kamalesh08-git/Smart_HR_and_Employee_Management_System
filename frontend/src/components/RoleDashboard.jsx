import React, { useState } from "react";
import "./RoleDashboard.css";
import Profile from "./Profile";
import CreateAccount from "./CreateAccount";
import ChangePassword from "./ChangePassword";

function RoleDashboard({ role }) {
  const [activePage, setActivePage] = useState("Dashboard");

  const menus = {
  Admin: ["Dashboard", "Users", "Employees", "Departments", "Reports", "Profile", "Change Password"],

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
        <p>Logout</p>
      </aside>

    <main className="role-content">
  {activePage === "Profile" ? (
  <Profile />
) : activePage === "Change Password" ? (
  <ChangePassword />
) : activePage === "CreateAccount" && role === "Admin" ? (
  <CreateAccount />
) : (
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
  )}
</main>  
    </div>
  );
}

export default RoleDashboard;
