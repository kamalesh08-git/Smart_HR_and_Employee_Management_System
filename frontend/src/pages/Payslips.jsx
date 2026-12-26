
import { useEffect, useState } from 'react'
import api from '../api'
import './payslips.css'

const formatCurrency = (amount, currency = 'INR') =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency,
    maximumFractionDigits: 0,
  }).format(Number(amount ?? 0))

function Payslips() {
  const [payslips, setPayslips] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [downloadingId, setDownloadingId] = useState(null)

  useEffect(() => {
    const fetchPayslips = async () => {
      setLoading(true)
      setError('')

      const token = localStorage.getItem('accessToken')

      if (!token) {
        setError('Please log in again to view your payslips.')
        setLoading(false)
        return
      }

      try {
        const response = await api.get('/payroll/my-payslips/', {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        })

        setPayslips(Array.isArray(response.data) ? response.data : [])
      } catch (err) {
        if (err.response?.status === 401) {
          setError('Your session has expired. Please log in again.')
        } else {
          setError('Unable to load your payslips. Please try again.')
        }
      } finally {
        setLoading(false)
      }
    }

    fetchPayslips()
  }, [])

  const handleDownload = async (slip) => {
    const token = localStorage.getItem('accessToken')

    if (!token) {
      setError('Please log in again to download your payslip.')
      return
    }

    setDownloadingId(slip.id)

    try {
      const response = await api.get(
        `/payroll/my-payslips/${slip.id}/pdf/`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
          responseType: 'blob',
        },
      )

      const blobUrl = window.URL.createObjectURL(
        new Blob([response.data], { type: 'application/pdf' }),
      )

      const link = document.createElement('a')
      link.href = blobUrl
      link.download = `payslip-${slip.employee_code}-${slip.pay_period_year}-${String(slip.pay_period_month).padStart(2, '0')}.pdf`
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(blobUrl)
    } catch {
      setError('Unable to download this payslip. Please try again.')
    } finally {
      setDownloadingId(null)
    }
  }

  if (loading) {
    return (
      <div className="payslips-page" role="status">
        <h1>My Payslips</h1>
        <p>Loading your payslips...</p>
      </div>
    )
  }

  return (
    <div className="payslips-page">
      <h1>My Payslips</h1>
      <p>View and download your finalized monthly salary slips.</p>

      {error && <p role="alert">{error}</p>}

      {payslips.length === 0 ? (
        <p role="status">
          No finalized or paid payslips are available for your employee account yet.
        </p>
      ) : (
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
              {payslips.map((slip) => (
                <tr key={slip.id}>
                  <td>{slip.month_label}</td>
                  <td>{formatCurrency(slip.basic_salary, slip.currency)}</td>
                  <td>{formatCurrency(slip.allowances, slip.currency)}</td>
                  <td>{formatCurrency(slip.gross_salary, slip.currency)}</td>
                  <td>{formatCurrency(slip.total_deductions, slip.currency)}</td>
                  <td>{formatCurrency(slip.net_salary, slip.currency)}</td>
                  <td>
                    <span className="payslip-status">
                      {slip.status}
                    </span>
                  </td>
                  <td>
                    <button
                      className="payslip-print-btn"
                      onClick={() => handleDownload(slip)}
                      disabled={downloadingId === slip.id}
                    >
                      {downloadingId === slip.id ? 'Downloading...' : 'Download PDF'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

export default Payslips
