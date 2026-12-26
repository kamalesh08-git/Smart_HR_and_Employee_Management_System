import { useState, useEffect } from 'react'
import api from '../api'
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts'

import './dashboard.css'

function Dashboard({ role }) {
    const [dashboardData, setDashboardData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [selectedDepartment, setSelectedDepartment] = useState('All')
  const [selectedPeriod, setSelectedPeriod] = useState('Last 7 Days')
  
  useEffect(() => {
    let isMounted = true

    const fetchDashboard = async () => {
      try {
        setLoading(true)
        setError('')

        const token = localStorage.getItem('accessToken')

        const params = {}

        if (role !== 'Employee') {
          params.period =
            selectedPeriod === 'Last 30 Days'
              ? '30d'
              : selectedPeriod === 'Last 90 Days'
                ? '90d'
                : '7d'

          params.department = selectedDepartment
        }

        const response = await api.get('/analytics/dashboard/', {
          params,
          headers: {
            Authorization: `Bearer ${token}`,
          },
        })

        if (isMounted) {
          setDashboardData(response.data)
        }
      } catch (err) {
        if (isMounted) {
          setError(
            err.response?.data?.error?.message ||
              'Unable to load dashboard data.'
          )
        }
      } finally {
        if (isMounted) {
          setLoading(false)
        }
      }
    }

    fetchDashboard()

    return () => {
      isMounted = false
    }
  }, [role, selectedDepartment, selectedPeriod])

if (loading) {
  return <div className="analytics-dashboard">Loading dashboard...</div>
}

if (error) {
  return (
    <div className="analytics-dashboard" role="alert">
      {error}
    </div>
  )
}

const downloadCSV = (reportType) => {
  const reports = {
    department: {
      filename: 'department-report.csv',
      rows: [
        ['Department', 'Employee Count'],
        ...realDepartmentData.map((item) => [
          item.department,
          item.employees,
        ]),
      ],
    },
    attendance: {
      filename: 'attendance-report.csv',
      rows: [
        ['Date', 'Present', 'Absent'],
        ...realAttendanceData.map((item) => [
          item.date ?? item.day,
          item.present,
          item.absent,
        ]),
      ],
    },
    leave: {
      filename: 'leave-report.csv',
      rows: [
        ['Status', 'Requests'],
        ...realLeaveData.map((item) => [
          item.status,
          item.requests,
        ]),
      ],
    },
    payroll: {
      filename: 'payroll-report.csv',
      rows: [
        ['Month', 'Year', 'Payroll Amount (INR)'],
        ...realPayrollData.map((item) => [
          item.month,
          item.year,
          item.amount,
        ]),
      ],
    },
  }

  const report = reports[reportType]

  if (!report) return

  const escapeCSV = (value) => {
    let text = String(value ?? '')

    if (/^[\s]*[=+\-@]/.test(text)) {
      text = `'${text}`
    }

    return `"${text.replace(/"/g, '""')}"`
  }

  const csvContent = report.rows
    .map((row) => row.map(escapeCSV).join(','))
    .join('\r\n')

  const blob = new Blob([csvContent], {
    type: 'text/csv;charset=utf-8;',
  })

  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')

  link.href = url
  link.download = report.filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)

  URL.revokeObjectURL(url)
}

  const isEmployee = role === 'Employee'
  const realDepartmentData = dashboardData?.department_distribution ?? []
  const realAttendanceData = dashboardData?.attendance_trends ?? []
  const realLeaveData = dashboardData?.leave_status_summary ?? []
  const realPayrollData = dashboardData?.monthly_payroll_overview ?? []

   const filteredDepartmentData = realDepartmentData
  const stats = isEmployee
    ? [
        { title: 'My Attendance', value: '22 Days' },
        { title: 'My Leave Requests', value: '2' },
        { title: 'My Leave Balance', value: '10 Days' },
      ]
   : [
    { title: 'Total Employees', value: dashboardData?.total_employees ?? 0 },
    { title: 'Present Today', value: dashboardData?.present_today ?? 0 },
    { title: 'On Leave', value: dashboardData?.on_leave_today ?? 0 },
    {
      title: 'Pending Leave Requests',
      value: dashboardData?.pending_leave_requests ?? 0,
    },
  ]

  return (
    <div className="analytics-dashboard">
      <h1>{role} Dashboard</h1>
      <p>Welcome to Smart HR and Employee Management System.</p>

      
{!isEmployee && (
  <div className="report-download">
    <button type="button" onClick={() => downloadCSV('department')}>
      Download Department Report (CSV)
    </button>
    <button type="button" onClick={() => downloadCSV('attendance')}>
      Download Attendance Report (CSV)
    </button>
    <button type="button" onClick={() => downloadCSV('leave')}>
      Download Leave Report (CSV)
    </button>
    <button type="button" onClick={() => downloadCSV('payroll')}>
      Download Payroll Report (CSV)
    </button>
  </div>
)}
      <div className="dashboard-cards">
        {stats.map((stat) => (
          <div className="stat-card" key={stat.title}>
            <h3>{stat.title}</h3>
            <h2>{stat.value}</h2>
          </div>
        ))}
      </div>

      {!isEmployee && (
        <div className="dashboard-filters">
          <div>
            <label htmlFor="period-filter">Date Period</label>
            <select
              id="period-filter"
              value={selectedPeriod}
              onChange={(event) => setSelectedPeriod(event.target.value)}
            >
              <option value="Last 7 Days">Last 7 Days</option>
              <option value="Last 30 Days">Last 30 Days</option>
              <option value="Last 90 Days">Last 90 Days</option>
            </select>
          </div>

          <div>
            <label htmlFor="department-filter">Department</label>
            <select
              id="department-filter"
              value={selectedDepartment}
              onChange={(event) => setSelectedDepartment(event.target.value)}
            >
              <option value="All">All Departments</option>
              <option value="IT">IT</option>
              <option value="HR">HR</option>
              <option value="Finance">Finance</option>
              <option value="Marketing">Marketing</option>
              <option value="Operations">Operations</option>
            </select>
          </div>
        </div>
      )}

           {!isEmployee && (
        <section className="chart-card">
          <h2>Employee Department Distribution</h2>
          <p>Employee distribution across departments.</p>

          <div className="chart-container">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={filteredDepartmentData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="department" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="employees" fill="#7450ad" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      )}
            {!isEmployee && (
        <section className="chart-card">
          <h2>Weekly Attendance Trends</h2>
          <p>Present and absent employee attendance records.</p>

          <div className="chart-container">
            <ResponsiveContainer width="100%" height="100%">
             <LineChart data={realAttendanceData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="day" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Line
                  type="monotone"
                  dataKey="present"
                  stroke="#2e9d63"
                  strokeWidth={3}
                />
                <Line
                  type="monotone"
                  dataKey="absent"
                  stroke="#e05252"
                  strokeWidth={3}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </section>
      )}
            {!isEmployee && (
        <section className="chart-card">
          <h2>Leave Request Status</h2>
          <p>Leave requests grouped by approval status.</p>

          <div className="chart-container">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={realLeaveData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="status" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="requests" fill="#e5a33d" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      )}
            {!isEmployee && (
        <section className="chart-card">
          <h2>Monthly Payroll Overview</h2>
          <p>Monthly payroll totals in INR.</p>

          <div className="chart-container">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={realPayrollData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip
                  formatter={(value) =>
                    `₹${Number(value).toLocaleString('en-IN')}`
                  }
                />
                <Bar dataKey="amount" fill="#7450ad" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      )}
    </div>
  )
}

export default Dashboard
