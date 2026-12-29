import api from '../api'

const reportEndpoints = {
  employees: '/reports/employees/csv/',
  departments: '/reports/departments/csv/',
  attendance: '/reports/attendance/csv/',
  leaves: '/reports/leaves/csv/',
  payroll: '/reports/payroll/csv/',
}

export const downloadReport = async (reportType) => {
  const endpoint = reportEndpoints[reportType]

  if (!endpoint) {
    throw new Error('Invalid report type.')
  }

  const token = localStorage.getItem('accessToken')

  if (!token) {
    throw new Error('Please log in to download reports.')
  }

  const response = await api.get(endpoint, {
    responseType: 'blob',
    headers: {
      Authorization: `Bearer ${token}`,
    },
  })

  const blob = new Blob([response.data], {
    type: 'text/csv;charset=utf-8;',
  })

  const url = window.URL.createObjectURL(blob)
  const link = document.createElement('a')

  link.href = url
  link.download = `${reportType}-report.csv`

  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)

   window.setTimeout(() => {
    window.URL.revokeObjectURL(url)
  }, 1000)
}