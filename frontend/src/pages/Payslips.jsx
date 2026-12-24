
import './payslips.css'

const formatCurrency = (amount) =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(amount)

function Payslips() {
  const payslips = [
    {
      id: 1,
      month: 'December 2026',
      basic: 30000,
      allowances: 5000,
      deductions: 2000,
    },
    {
      id: 2,
      month: 'November 2026',
      basic: 30000,
      allowances: 5000,
      deductions: 2000,
    },
    {
      id: 3,
      month: 'October 2026',
      basic: 30000,
      allowances: 5000,
      deductions: 2000,
    },
  ]

  const handlePrint = (slip) => {
    const printWindow = window.open('', '_blank', 'width=800,height=700')

    if (!printWindow) {
      alert('Please allow pop-ups to print your payslip.')
      return
    }

    const gross = slip.basic + slip.allowances
    const net = gross - slip.deductions

    printWindow.document.write(`
      <!DOCTYPE html>
      <html>
        <head>
          <title>Payslip - ${slip.month}</title>
          <style>
            @page {
              size: A4 portrait;
              margin: 20mm;
            }

            body {
              font-family: Arial, sans-serif;
              color: #1e293b;
              padding: 20px;
              line-height: 1.6;
            }

            h1 {
              text-align: center;
              margin-bottom: 30px;
            }

            h2 {
              border-bottom: 2px solid #2563eb;
              padding-bottom: 10px;
            }

            .details {
              margin-bottom: 25px;
            }

            .salary-row {
              display: flex;
              justify-content: space-between;
              padding: 12px 0;
              border-bottom: 1px solid #e2e8f0;
            }

            .net {
              margin-top: 20px;
              padding: 15px;
              background: #eff6ff;
              color: #1d4ed8;
              font-size: 20px;
              font-weight: bold;
            }

            .notice {
              margin-top: 25px;
              color: #92400e;
              font-size: 13px;
            }
          </style>
        </head>

        <body>
          <h1>Employee Payslip</h1>

          <div class="details">
            <p><strong>Employee:</strong> Rahul Kumar</p>
            <p><strong>Employee ID:</strong> EMP001</p>
            <p><strong>Department:</strong> IT</p>
            <p><strong>Salary Period:</strong> ${slip.month}</p>
          </div>

          <h2>Salary Details</h2>

          <div class="salary-row">
            <span>Basic Salary</span>
            <strong>${formatCurrency(slip.basic)}</strong>
          </div>

          <div class="salary-row">
            <span>Allowances</span>
            <strong>${formatCurrency(slip.allowances)}</strong>
          </div>

          <div class="salary-row">
            <span>Gross Salary</span>
            <strong>${formatCurrency(gross)}</strong>
          </div>

          <div class="salary-row">
            <span>Deductions</span>
            <strong>${formatCurrency(slip.deductions)}</strong>
          </div>

          <div class="net">
            Net Salary: ${formatCurrency(net)}
          </div>

          <p class="notice">
            Demo record — payment not verified.
          </p>

          <script>
            window.onload = function () {
              window.focus()
              window.print()
            }
          </script>
        </body>
      </html>
    `)

    printWindow.document.close()
  }

  return (
    <div className="payslips-page">
      <h1>My Payslips</h1>
      <p>View and print your monthly salary slips.</p>

      <div className="payslips-demo-notice" role="status">
        Demo data only — actual payment and downloadable PDF verification
        is pending backend integration.
      </div>

      <div className="payslips-table-container">
        <table className="payslips-table">
          <thead>
            <tr>
              <th>Month</th>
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
            {payslips.map((slip) => {
              const gross = slip.basic + slip.allowances
              const net = gross - slip.deductions

              return (
                <tr key={slip.id}>
                  <td>{slip.month}</td>
                  <td>{formatCurrency(slip.basic)}</td>
                  <td>{formatCurrency(slip.allowances)}</td>
                  <td>{formatCurrency(gross)}</td>
                  <td>{formatCurrency(slip.deductions)}</td>
                  <td>{formatCurrency(net)}</td>
                  <td>
                    <span className="payslip-status">
                      Demo — Unverified
                    </span>
                  </td>
                  <td>
                    <button
                      className="payslip-print-btn"
                      onClick={() => handlePrint(slip)}
                    >
                      Print
                    </button>
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}

export default Payslips
