import './salary.css'

const formatCurrency = (amount) =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(amount)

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
  }

  const grossSalary = salary.basicSalary + salary.allowances
  const netSalary = grossSalary - salary.deductions

  return (
    <div className="salary-page">
      <h1>My Salary</h1>
      <p>View your salary details and payment information.</p>

      <div className="salary-demo-notice" role="status">
        Demo data only — live payroll and payment information is pending.
      </div>

      <div className="salary-profile">
        <h2>{salary.employeeName}</h2>
        <p>Employee ID: {salary.employeeId}</p>
        <p>Department: {salary.department}</p>
        <p>Designation: {salary.designation}</p>
      </div>

      <div className="salary-card">
        <h2>Salary Details</h2>

        <p><strong>Salary Period:</strong> {salary.month}</p>
        <p><strong>Basic Salary:</strong> {formatCurrency(salary.basicSalary)}</p>
        <p><strong>Allowances:</strong> {formatCurrency(salary.allowances)}</p>
        <p><strong>Gross Salary:</strong> {formatCurrency(grossSalary)}</p>
        <p><strong>Deductions:</strong> {formatCurrency(salary.deductions)}</p>

        <div className="net-salary">
          <span>Net Salary</span>
          <h2>{formatCurrency(netSalary)}</h2>
        </div>

        <p className="salary-status">
          Demo Status: Payment not verified
        </p>
      </div>
    </div>
  )
}

export default Salary