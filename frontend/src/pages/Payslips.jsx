import React from 'react'
import './payslips.css'

function Payslips() {
  const payslips = [
    {
      id: 1,
      month: 'December 2026',
      basic: 30000,
      allowances: 5000,
      deductions: 2000,
      net: 33000,
      status: 'Paid'
    },
    {
      id: 2,
      month: 'November 2026',
      basic: 30000,
      allowances: 5000,
      deductions: 2000,
      net: 33000,
      status: 'Paid'
    },
    {
      id: 3,
      month: 'October 2026',
      basic: 30000,
      allowances: 5000,
      deductions: 2000,
      net: 33000,
      status: 'Paid'
    }
  ]

  const handlePrint = () => {
    window.print()
  }

  return (
    <div className="payslips-page">
      <h1>My Payslips</h1>
      <p>View and print your monthly salary slips.</p>

      <div className="payslips-table-container">
        <table className="payslips-table">
          <thead>
            <tr>
              <th>Month</th>
              <th>Basic Salary</th>
              <th>Allowances</th>
              <th>Deductions</th>
              <th>Net Salary</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>
            {payslips.map((slip) => (
              <tr key={slip.id}>
                <td>{slip.month}</td>
                <td>₹{slip.basic.toLocaleString('en-IN')}</td>
                <td>₹{slip.allowances.toLocaleString('en-IN')}</td>
                <td>₹{slip.deductions.toLocaleString('en-IN')}</td>
                <td>₹{slip.net.toLocaleString('en-IN')}</td>
                <td>
                  <span className="payslip-status">{slip.status}</span>
                </td>
                <td>
                  <button onClick={handlePrint}>Print</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

export default Payslips