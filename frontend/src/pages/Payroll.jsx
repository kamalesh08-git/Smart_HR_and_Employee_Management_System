import { useCallback, useEffect, useState } from "react";
import api from "../api";
import "./payroll.css";

const formatCurrency = (amount) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
  }).format(Number(amount) || 0);

const months = [
  { label: "October 2026", value: "10-2026" },
  { label: "November 2026", value: "11-2026" },
  { label: "December 2026", value: "12-2026" },
  { label: "January 2027", value: "1-2027" },
];

function Payroll() {
  const [records, setRecords] = useState([]);
  const [summary, setSummary] = useState({});
  const [selectedMonth, setSelectedMonth] = useState("12-2026");
  const [departmentFilter, setDepartmentFilter] = useState("All");
  const [searchTerm, setSearchTerm] = useState("");
  const [selectedEmployee, setSelectedEmployee] = useState(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const [month, year] = selectedMonth.split("-").map(Number);

  const loadPayroll = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const params = {
        month,
        year,
      };

      if (departmentFilter !== "All") {
        params.department = departmentFilter;
      }

      const [recordsResponse, summaryResponse] = await Promise.all([
        api.get("/payroll/records/", { params }),
        api.get("/payroll/records/summary/", { params }),
      ]);

      const data = recordsResponse.data;
      setRecords(
        Array.isArray(data) ? data : data.results || []
      );
      setSummary(summaryResponse.data || {});
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        err.response?.data?.error?.message ||
        "Unable to load payroll records. Please try again."
      );
        } finally {
      setLoading(false);
    }
  }, [month, year, departmentFilter]);

  useEffect(() => {
  const timer = window.setTimeout(() => {
    loadPayroll();
  }, 0);

  return () => window.clearTimeout(timer);
}, [loadPayroll]);

  const departments = [
    ...new Set(
      records
        .map((record) => record.department_name)
        .filter(Boolean)
    ),
  ];

  const filteredRecords = records.filter((record) => {
    const search = searchTerm.toLowerCase();

    return (
      (record.employee_name || "").toLowerCase().includes(search) ||
      (record.employee_code || "").toLowerCase().includes(search)
    );
  });

  const generatePayroll = async () => {
    const confirmed = window.confirm(
      `Generate payroll for ${months.find((item) => item.value === selectedMonth)?.label}? This will create draft payroll records for eligible employees who do not already have records for this month.`
    );

    if (!confirmed) return;

    try {
      setGenerating(true);
      setMessage("");
      setError("");

      const response = await api.post("/payroll/generate/", {
        month,
        year,
        working_days: 22,
        ...(departmentFilter !== "All"
          ? { department: departmentFilter }
          : {}),
      });

      setMessage(
        `Payroll generated successfully. Created: ${response.data.created_count}, Skipped: ${response.data.skipped_count}.`
      );

      await loadPayroll();
    } catch (err) {
      setError(
        err.response?.data?.error?.message ||
        err.response?.data?.detail ||
        "Unable to generate payroll."
      );
    } finally {
      setGenerating(false);
    }
  };

  const finalizePayroll = async (record) => {
    const confirmed = window.confirm(
      `Are you sure you want to finalize payroll for ${record.employee_name}?`
    );

    if (!confirmed) return;

    try {
      setError("");
      setMessage("");

      await api.post(`/payroll/records/${record.id}/finalize/`);

      setSelectedEmployee(null);
      setMessage(`Payroll finalized for ${record.employee_name}.`);

      await loadPayroll();
    } catch (err) {
      setError(
        err.response?.data?.error?.message ||
        err.response?.data?.detail ||
        "Unable to finalize payroll."
      );
    }
  };

  return (
    <div className="payroll-page">
      <h1>Payroll Management</h1>
      <p>Manage monthly employee salary calculations.</p>

      <div className="payroll-controls">
        <div>
          <label htmlFor="payroll-month">Payroll Month</label>
          <select
            id="payroll-month"
            value={selectedMonth}
            onChange={(event) => setSelectedMonth(event.target.value)}
          >
            {months.map((item) => (
              <option key={item.value} value={item.value}>
                {item.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label htmlFor="payroll-department">Department</label>
          <select
            id="payroll-department"
            value={departmentFilter}
            onChange={(event) => setDepartmentFilter(event.target.value)}
          >
            <option value="All">All Departments</option>
            {departments.map((department) => (
              <option key={department} value={department}>
                {department}
              </option>
            ))}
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

        <button
          className="pay-btn"
          onClick={generatePayroll}
          disabled={generating || loading}
        >
          {generating ? "Generating..." : "Generate Payroll"}
        </button>
      </div>

      {message && (
        <p className="payroll-message" role="status">
          {message}
        </p>
      )}

      {error && (
        <p className="payroll-error" role="alert">
          {error}
        </p>
      )}

      <div className="payroll-summary">
        <div className="payroll-card">
          <h3>Total Net Payroll</h3>
          <h2>{formatCurrency(summary.total_net_payroll)}</h2>
        </div>

        <div className="payroll-card">
          <h3>Draft Records</h3>
          <h2>{summary.draft_count ?? 0}</h2>
        </div>

        <div className="payroll-card">
          <h3>Finalized Records</h3>
          <h2>{summary.finalized_count ?? 0}</h2>
        </div>
      </div>

      <div className="payroll-table-container">
        <h2>Monthly Payroll Records</h2>

        {loading ? (
          <p>Loading payroll records...</p>
        ) : (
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
              {filteredRecords.length === 0 ? (
                <tr>
                  <td colSpan="10">No payroll records found.</td>
                </tr>
              ) : (
                filteredRecords.map((record) => {
                  const status = record.status || record.payment_status || "";
                  const statusClass = status.toLowerCase();

                  return (
                    <tr key={record.id}>
                      <td>{record.employee_code}</td>
                      <td>{record.employee_name}</td>
                      <td>{record.department_name}</td>
                      <td>{formatCurrency(record.basic_salary)}</td>
                      <td>{formatCurrency(record.allowances)}</td>
                      <td>{formatCurrency(record.gross_salary)}</td>
                      <td>{formatCurrency(record.total_deductions)}</td>
                      <td>{formatCurrency(record.net_salary)}</td>
                      <td>
                        <span className={`payroll-status ${statusClass}`}>
                          {status}
                        </span>
                      </td>
                      <td>
                        <button
                          className="pay-btn"
                          onClick={() => setSelectedEmployee(record)}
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
        )}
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

            <p><strong>Employee:</strong> {selectedEmployee.employee_name}</p>
            <p><strong>Employee ID:</strong> {selectedEmployee.employee_code}</p>
            <p><strong>Month:</strong> {selectedEmployee.month_label}</p>
            <p><strong>Basic Salary:</strong> {formatCurrency(selectedEmployee.basic_salary)}</p>
            <p><strong>Allowances:</strong> {formatCurrency(selectedEmployee.allowances)}</p>
            <p><strong>Gross Salary:</strong> {formatCurrency(selectedEmployee.gross_salary)}</p>
            <p><strong>Deductions:</strong> {formatCurrency(selectedEmployee.total_deductions)}</p>

            <h3>
              Net Salary: {formatCurrency(selectedEmployee.net_salary)}
            </h3>

            <p>Status: {selectedEmployee.status}</p>

            <div className="payroll-modal-actions">
              <button
                className="payroll-cancel-btn"
                onClick={() => setSelectedEmployee(null)}
              >
                Close
              </button>

              {selectedEmployee.payment_status === "DRAFT" && (
                <button
                  className="pay-btn"
                  onClick={() => finalizePayroll(selectedEmployee)}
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
