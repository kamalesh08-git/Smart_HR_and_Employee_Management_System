
import { useEffect, useState } from 'react'
import api from '../api'
import './salary.css'

const formatCurrency = (amount, currency = 'INR') =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency,
    maximumFractionDigits: 0,
  }).format(Number(amount ?? 0))

function Salary() {
  const [salary, setSalary] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [notFound, setNotFound] = useState(false)

  useEffect(() => {
    const fetchSalary = async () => {
      setLoading(true)
      setError('')
      setNotFound(false)

      const token = localStorage.getItem('accessToken')

      if (!token) {
        setError('Please log in again to view your salary details.')
        setLoading(false)
        return
      }

      try {
        const response = await api.get('/payroll/my-salary/', {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        })

        setSalary(response.data)
      } catch (err) {
        if (err.response?.status === 404) {
          setNotFound(true)
        } else if (err.response?.status === 401) {
          setError('Your session has expired. Please log in again.')
        } else {
          setError('Unable to load salary details. Please try again.')
        }
      } finally {
        setLoading(false)
      }
    }

    fetchSalary()
  }, [])

  if (loading) {
    return (
      <div className="salary-page" role="status">
        <h1>My Salary</h1>
        <p>Loading your salary details...</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="salary-page">
        <h1>My Salary</h1>
        <p role="alert">{error}</p>
      </div>
    )
  }

  if (notFound || !salary) {
    return (
      <div className="salary-page">
        <h1>My Salary</h1>
        <p>No salary structure has been configured for your employee account yet.</p>
      </div>
    )
  }

  const payroll = salary.latest_payroll
  const currency = salary.currency || 'INR'

  return (
    <div className="salary-page">
      <h1>My Salary</h1>
      <p>View your salary details and payment information.</p>

      <div className="salary-profile">
        <h2>{salary.employee_name}</h2>
        <p>Employee ID: {salary.employee_code}</p>
        <p>Department: {salary.department_name}</p>
        <p>Designation: {salary.designation_name}</p>
      </div>

      <div className="salary-card">
        <h2>Salary Details</h2>

        <p>
          <strong>Effective From:</strong> {salary.effective_from}
        </p>
        <p>
          <strong>Basic Salary:</strong> {formatCurrency(salary.basic_salary, currency)}
        </p>
        <p>
          <strong>Allowances:</strong> {formatCurrency(salary.allowances, currency)}
        </p>
        <p>
          <strong>Gross Salary:</strong> {formatCurrency(salary.gross_salary, currency)}
        </p>
        <p>
          <strong>Deductions:</strong> {formatCurrency(salary.deductions, currency)}
        </p>

        <div className="net-salary">
          <span>Net Salary</span>
          <h2>{formatCurrency(salary.net_salary, currency)}</h2>
        </div>

        {payroll ? (
          <div className="salary-status">
            <p><strong>Latest Payroll:</strong> {payroll.month_label}</p>
            <p><strong>Payment Status:</strong> {payroll.status}</p>
            {payroll.paid_at && (
              <p><strong>Paid At:</strong> {new Date(payroll.paid_at).toLocaleString('en-IN')}</p>
            )}
          </div>
        ) : (
          <p className="salary-status">
            No finalized or paid payroll record is available yet.
          </p>
        )}
      </div>
    </div>
  )
}

export default Salary
