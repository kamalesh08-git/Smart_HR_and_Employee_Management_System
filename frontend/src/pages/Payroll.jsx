import { useState } from "react";
import "./payroll.css";

const initialEmployees = [
  {
    id: 1,
    employeeId: "EMP001",
    name: "Rahul Kumar",
    department: "IT",
    basicSalary: 30000,
    allowances: 5000,
    deductions: 2000,
    status: "Draft",
  },
  {
    id: 2,
    employeeId: "EMP002",
    name: "Priya Sharma",
    department: "HR",
    basicSalary: 35000,
    allowances: 6000,
    deductions: 2500,
    status: "Draft",
  },
  {
    id: 3,
    employeeId: "EMP003",
    name: "Arjun Reddy",
    department: "Finance",
    basicSalary: 28000,
    allowances: 4000,
    deductions: 1500,
    status: "Draft",
  },
];

const formatCurrency = (amount) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(amount);

function Payroll() {
  const [employees, setEmployees] = useState(initialEmployees);
  const [selectedMonth, setSelectedMonth] = useState("December 2026");
  const [departmentFilter, setDepartmentFilter] = useState("All");
  const [searchTerm, setSearchTerm] = useState("");
  const [selectedEmployee, setSelectedEmployee] = useState(null);
  const [message, setMessage] = useState("");

  const filteredEmployees = employees.filter((employee) => {
    const matchesDepartment =
      departmentFilter === "All" ||
      employee.department === departmentFilter;

    const matchesSearch =
      employee.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      employee.employeeId.toLowerCase().includes(searchTerm.toLowerCase());

    return matchesDepartment && matchesSearch;
  });

  const totalPayroll = filteredEmployees.reduce(
    (total, employee) =>
      total + employee.basicSalary + employee.allowances - employee.deductions,
    0
  );

  const draftCount = filteredEmployees.filter(
    (employee) => employee.status === "Draft"
  ).length;

  const finalizedCount = filteredEmployees.filter(
    (employee) => employee.status === "Finalized"
  ).length;

  const finalizePayroll = (id) => {
    const employee = employees.find((item) => item.id === id);

    if (!employee || employee.status === "Finalized") {
      return;
    }

    const confirmed = window.confirm(
      `Finalize payroll for ${employee.name} for ${selectedMonth}?`
    );

    if (!confirmed) return;

    setEmployees((previous) =>
      previous.map((item) =>
        item.id === id ? { ...item, status: "Finalized" } : item
      )
    );

    setSelectedEmployee(null);
    setMessage(`Payroll finalized for ${employee.name}. Demo only.`);
  };

  const generatePayroll = () => {
    setMessage(
      `Demo payroll for ${selectedMonth} is ready for review.`
    );
  };

  return (
    <div className="payroll-page">
      <h1>Payroll Management</h1>
      <p>Manage monthly employee salary calculations.</p>

      <div className="payroll-demo-notice" role="status">
        Demo data only — payroll backend API integration is pending.
      </div>

      <div className="payroll-controls">
        <div>
          <label htmlFor="payroll-month">Payroll Month</label>
          <select
            id="payroll-month"
            value={selectedMonth}
            onChange={(event) => setSelectedMonth(event.target.value)}
          >
            <option>October 2026</option>
            <option>November 2026</option>
            <option>December 2026</option>
          </select>
        </div>

        <div>
          <label htmlFor="payroll-department">Department</label>
          <select
            id="payroll-department"
            value={departmentFilter}
            onChange={(event) => setDepartmentFilter(event.target.value)}
          >
            <option>All</option>
            <option>IT</option>
            <option>HR</option>
            <option>Finance</option>
          </select>
        </div>

        <div>
          <label htmlFor="payroll-search">Search Employee</label>
          <input
            id="payroll-search"
            type="search"
            placeholder="Name or employee ID"
            value={searchTerm}
            onChange={(event) => setSearchTerm(event.target.value)}
          />
        </div>

        <button className="pay-btn" onClick={generatePayroll}>
          Generate Payroll
        </button>
      </div>

      {message && (
        <p className="payroll-message" role="status">
          {message}
        </p>
      )}

      <div className="payroll-summary">
        <div className="payroll-card">
          <h3>Total Net Payroll</h3>
          <h2>{formatCurrency(totalPayroll)}</h2>
        </div>

        <div className="payroll-card">
          <h3>Draft Records</h3>
          <h2>{draftCount}</h2>
        </div>

        <div className="payroll-card">
          <h3>Finalized Records</h3>
          <h2>{finalizedCount}</h2>
        </div>
      </div>

      <div className="payroll-table-container">
        <h2>Monthly Payroll Records</h2>

        <table>
          <thead>
            <tr>
              <th>Employee ID</th>
              <th>Employee</th>
              <th>Department</th>
              <th>Basic Salary</th>
              <th>Allowances</th>
              <th>Gross Salary</th>
              <th>Deductions</th>
              <th>Net Salary</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>
            {filteredEmployees.length === 0 ? (
              <tr>
                <td colSpan="10">No employees found.</td>
              </tr>
            ) : (
              filteredEmployees.map((employee) => {
                const grossSalary =
                  employee.basicSalary + employee.allowances;

                const netSalary = grossSalary - employee.deductions;

                return (
                  <tr key={employee.id}>
                    <td>{employee.employeeId}</td>
                    <td>{employee.name}</td>
                    <td>{employee.department}</td>
                    <td>{formatCurrency(employee.basicSalary)}</td>
                    <td>{formatCurrency(employee.allowances)}</td>
                    <td>{formatCurrency(grossSalary)}</td>
                    <td>{formatCurrency(employee.deductions)}</td>
                    <td>{formatCurrency(netSalary)}</td>
                    <td>
                      <span
                        className={`payroll-status ${employee.status.toLowerCase()}`}
                      >
                        {employee.status}
                      </span>
                    </td>
                    <td>
                      <button
                        className="pay-btn"
                        onClick={() => setSelectedEmployee(employee)}
                      >
                        Preview
                      </button>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {selectedEmployee && (
        <div className="payroll-modal-overlay">
          <div
            className="payroll-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="payroll-preview-title"
          >
            <h2 id="payroll-preview-title">Payroll Preview</h2>
            <p><strong>Employee:</strong> {selectedEmployee.name}</p>
            <p><strong>Employee ID:</strong> {selectedEmployee.employeeId}</p>
            <p><strong>Month:</strong> {selectedMonth}</p>
            <p>
              <strong>Basic Salary:</strong>{" "}
              {formatCurrency(selectedEmployee.basicSalary)}
            </p>
            <p>
              <strong>Allowances:</strong>{" "}
              {formatCurrency(selectedEmployee.allowances)}
            </p>
            <p>
              <strong>Gross Salary:</strong>{" "}
              {formatCurrency(
                selectedEmployee.basicSalary + selectedEmployee.allowances
              )}
            </p>
            <p>
              <strong>Deductions:</strong>{" "}
              {formatCurrency(selectedEmployee.deductions)}
            </p>
            <h3>
              Net Salary:{" "}
              {formatCurrency(
                selectedEmployee.basicSalary +
                  selectedEmployee.allowances -
                  selectedEmployee.deductions
              )}
            </h3>

            <p>Status: {selectedEmployee.status}</p>

            <div className="payroll-modal-actions">
              <button
                className="payroll-cancel-btn"
                onClick={() => setSelectedEmployee(null)}
              >
                Close
              </button>

              {selectedEmployee.status === "Draft" && (
                <button
                  className="pay-btn"
                  onClick={() => finalizePayroll(selectedEmployee.id)}
                >
                  Finalize Payroll
                </button>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default Payroll;