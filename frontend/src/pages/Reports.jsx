
import { useState } from 'react'
import './reports.css'
import { downloadReport } from '../utils/downloadReport'

function Reports() {
  const [reportType, setReportType] = useState('All')
  const [searchTerm, setSearchTerm] = useState('')

  const reports = [
    { id: 1, name: 'Employee Report', category: 'Employees', date: '2026-12-17', description: 'Employee details and department information' },
    { id: 2, name: 'Attendance Report', category: 'Attendance', date: '2026-12-17', description: 'Daily employee attendance records' },
    { id: 3, name: 'Leave Report', category: 'Leave', date: '2026-12-16', description: 'Employee leave requests and status' },
    { id: 4, name: 'Payroll Report', category: 'Payroll', date: '2026-12-17', description: 'Employee salary and payment details' },
    { id: 5, name: 'Department Report', category: 'Departments', date: '2026-12-15', description: 'Department-wise employee information' }
  ]

  const filteredReports = reports.filter(report => {
    const matchesType = reportType === 'All' || report.category === reportType
    const matchesSearch =
      report.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      report.category.toLowerCase().includes(searchTerm.toLowerCase())

    return matchesType && matchesSearch
  })

  return (
    <div className="reports-page">
      <h1>Reports Management</h1>
      <p>View and manage employee management reports.</p>

      <div className="report-summary">
        <div className="report-card">
          <h3>Total Reports</h3>
          <h2>{reports.length}</h2>
        </div>

        <div className="report-card">
          <h3>Report Categories</h3>
          <h2>5</h2>
        </div>
      </div>

      <div className="report-controls">
        <input
          type="text"
          placeholder="Search reports..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />

        <select
          value={reportType}
          onChange={(e) => setReportType(e.target.value)}
        >
          <option value="All">All Categories</option>
          <option value="Employees">Employees</option>
          <option value="Attendance">Attendance</option>
          <option value="Leave">Leave</option>
          <option value="Payroll">Payroll</option>
          <option value="Departments">Departments</option>
        </select>
      </div>

      <div className="reports-table-container">
        <table className="reports-table">
          <thead>
            <tr>
              <th>Report Name</th>
              <th>Category</th>
              <th>Date</th>
              <th>Description</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>
            {filteredReports.length > 0 ? (
              filteredReports.map(report => (
                <tr key={report.id}>
                  <td>{report.name}</td>
                  <td>{report.category}</td>
                  <td>{report.date}</td>
                  <td>{report.description}</td>
                  <td>
                    <button
                      type="button"
                      onClick={async () => {
                        try {
                          await downloadReport('employees')
                        } catch {
                          alert('Unable to download the report. Please try again.')
                        }
                      }}
                    >
                      Download CSV
                    </button>
                  </td>
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan="5">No reports found.</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}

export default Reports
