
import React, { useState } from "react";
import "./payroll.css";

function Payroll() {
  const [employees, setEmployees] = useState([
    {
      id: 1,
      name: "Rahul Kumar",
      department: "IT",
      basicSalary: 30000,
      allowances: 5000,
      deductions: 2000,
      status: "Paid",
    },
    {
      id: 2,
      name: "Priya Sharma",
      department: "HR",
      basicSalary: 35000,
      allowances: 6000,
      deductions: 2500,
      status: "Pending",
    },
    {
      id: 3,
      name: "Arjun Reddy",
      department: "Finance",
      basicSalary: 28000,
      allowances: 4000,
      deductions: 1500,
      status: "Paid",
    },
  ]);

  const updateStatus = (id) => {
    setEmployees((previous) =>
      previous.map((employee) =>
        employee.id === id
          ? { ...employee, status: "Paid" }
          : employee
      )
    );
  };

  const totalPayroll = employees.reduce(
    (total, employee) =>
      total +
      employee.basicSalary +
      employee.allowances -
      employee.deductions,
    0
  );

  const pendingCount = employees.filter(
    (employee) => employee.status === "Pending"
  ).length;

  const paidCount = employees.filter(
    (employee) => employee.status === "Paid"
  ).length;

  return (
    <div className="payroll-page">
      <h1>Payroll Management</h1>
      <p>Manage employee salaries and payment details.</p>

      <div className="payroll-summary">
        <div className="payroll-card">
          <h3>Total Payroll</h3>
          <h2>₹{totalPayroll.toLocaleString("en-IN")}</h2>
        </div>

        <div className="payroll-card">
          <h3>Paid Employees</h3>
          <h2>{paidCount}</h2>
        </div>

        <div className="payroll-card">
          <h3>Pending Payments</h3>
          <h2>{pendingCount}</h2>
        </div>
      </div>

      <div className="payroll-table-container">
        <table>
          <thead>
            <tr>
              <th>Employee</th>
              <th>Department</th>
              <th>Basic Salary</th>
              <th>Allowances</th>
              <th>Deductions</th>
              <th>Net Salary</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>
            {employees.map((employee) => {
              const netSalary =
                employee.basicSalary +
                employee.allowances -
                employee.deductions;

              return (
                <tr key={employee.id}>
                  <td>{employee.name}</td>
                  <td>{employee.department}</td>
                  <td>₹{employee.basicSalary.toLocaleString("en-IN")}</td>
                  <td>₹{employee.allowances.toLocaleString("en-IN")}</td>
                  <td>₹{employee.deductions.toLocaleString("en-IN")}</td>
                  <td>₹{netSalary.toLocaleString("en-IN")}</td>
                  <td>
                    <span className={`payroll-status ${employee.status.toLowerCase()}`}>
                      {employee.status}
                    </span>
                  </td>
                  <td>
                    {employee.status === "Pending" ? (
                      <button
                        className="pay-btn"
                        onClick={() => updateStatus(employee.id)}
                      >
                        Mark as Paid
                      </button>
                    ) : (
                      <span>Completed</span>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default Payroll;
