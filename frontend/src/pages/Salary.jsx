import React from 'react'
import './salary.css'

function Salary() {
  const salary = {
    employeeName: 'Rahul Kumar',
    employeeId: 'EMP001',
    department: 'IT',
    designation: 'Software Developer',
    month: 'December 2026',
    basicSalary: 30000,
    allowances: 5000,
    deductions: 2000,
    netSalary: 33000,
    status: 'Paid'
  }

  return (
    <div className="salary-page">
      <h1>My Salary</h1>
      <p>View your salary details and payment information.</p>

      <div className="salary-profile">
        <h2>{salary.employeeName}</h2>
        <p>Employee ID: {salary.employeeId}</p>
        <p>Department: {salary.department}</p>
        <p>Designation: {salary.designation}</p>
      </div>

      <div className="salary-card">
        <h2>Salary Details</h2>
        <p><strong>Salary Period:</strong> {salary.month}</p>
        <p><strong>Basic Salary:</strong> ₹{salary.basicSalary.toLocaleString('en-IN')}</p>
        <p><strong>Allowances:</strong> ₹{salary.allowances.toLocaleString('en-IN')}</p>
        <p><strong>Deductions:</strong> ₹{salary.deductions.toLocaleString('en-IN')}</p>

        <div className="net-salary">
          <span>Net Salary</span>
          <h2>₹{salary.netSalary.toLocaleString('en-IN')}</h2>
        </div>

        <p className="salary-status">
          Payment Status: {salary.status}
        </p>
      </div>
    </div>
  )
}

export default Salary