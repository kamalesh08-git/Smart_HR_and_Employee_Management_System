import { useEffect, useState } from 'react'
import api from '../api'
import './employees.css'

function Employees() {
  const [employees, setEmployees] = useState([])
  const [departments, setDepartments] = useState([])
  const [designations, setDesignations] = useState([])

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  const [search, setSearch] = useState('')
  const [departmentFilter, setDepartmentFilter] = useState('All')
  const [currentPage, setCurrentPage] = useState(1)
  const [refreshKey, setRefreshKey] = useState(0)
  const [totalPages, setTotalPages] = useState(1)
  const employeesPerPage = 5

  const [showForm, setShowForm] = useState(false)
  const [editingId, setEditingId] = useState(null)
  const [selectedEmployee, setSelectedEmployee] = useState(null)

  const emptyForm = {
    name: '',
    email: '',
    department: '',
    designation: '',
  }

  const [newEmployee, setNewEmployee] = useState(emptyForm)

  const getAuthConfig = () => {
    const token = localStorage.getItem('accessToken')
    return {
      headers: { Authorization: `Bearer ${token}` },
    }
  }

  useEffect(() => {
    api.get('/departments/', getAuthConfig())
      .then(response => {
        setDepartments(response.data.results || response.data)
      })
      .catch(() => setError('Unable to load departments.'))

    api.get('/designations/', getAuthConfig())
      .then(response => {
        setDesignations(response.data.results || response.data)
      })
      .catch(() => setError('Unable to load designations.'))
  }, [])

 useEffect(() => {
  let cancelled = false

  const params = new URLSearchParams({
      page: currentPage,
      page_size: employeesPerPage,
    })

    if (search.trim()) {
      params.append('search', search.trim())
    }

    if (departmentFilter !== 'All') {
      params.append('department', departmentFilter)
    }

    api.get(`/employees/?${params.toString()}`, getAuthConfig())
      .then(response => {
        if (cancelled) return

        const data = response.data
        setEmployees(data.results || data)
        setTotalPages(
          Math.max(1, Math.ceil((data.count || 0) / employeesPerPage))
        )
      })
      .catch(() => {
        if (!cancelled) {
          setError('Unable to load employees. Please try again.')
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [search, departmentFilter, currentPage, refreshKey])

  const resetForm = () => {
    setNewEmployee(emptyForm)
    setEditingId(null)
    setShowForm(false)
  }

  const handleAddEmployee = async (e) => {
    e.preventDefault()
    setError('')
    setMessage('')

    try {
      await api.post('/employees/', {
        name: newEmployee.name.trim(),
        email: newEmployee.email.trim(),
        department: Number(newEmployee.department),
        designation: Number(newEmployee.designation),
      }, getAuthConfig())

      resetForm()
setCurrentPage(1)
setRefreshKey(previous => previous + 1)
setMessage('Employee added successfully.')
    } catch (err) {
      setError(
        err.response?.data?.email?.[0] ||
        err.response?.data?.detail ||
        'Unable to add employee. Please check the entered details.'
      )
    }
  }

  const handleEditEmployee = (employee) => {
    setEditingId(employee.id)
    setNewEmployee({
      name: employee.full_name || employee.name || '',
      email: employee.email || '',
      department: String(employee.department || ''),
      designation: String(employee.designation || ''),
    })
    setShowForm(true)
    setError('')
    setMessage('')
  }

  const handleUpdateEmployee = async (e) => {
    e.preventDefault()
    setError('')
    setMessage('')

    try {
      await api.patch(`/employees/${editingId}/`, {
        name: newEmployee.name.trim(),
        email: newEmployee.email.trim(),
        department: Number(newEmployee.department),
        designation: Number(newEmployee.designation),
      }, getAuthConfig())

      resetForm()
setMessage('Employee updated successfully.')
setCurrentPage(1)
setRefreshKey(previous => previous + 1)
    } catch (err) {
      setError(
        err.response?.data?.email?.[0] ||
        err.response?.data?.detail ||
        'Unable to update employee. Please check the entered details.'
      )
    }
  }

  const deactivateEmployee = async (id) => {
    if (!window.confirm('Are you sure you want to deactivate this employee?')) {
      return
    }

    setError('')
    setMessage('')

    try {
      await api.post(`/employees/${id}/deactivate/`, {}, getAuthConfig())
      setMessage('Employee deactivated successfully.')

      const response = await api.get(
        `/employees/?page=${currentPage}&page_size=${employeesPerPage}`,
        getAuthConfig()
      )

      setEmployees(response.data.results || response.data)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to deactivate employee.'
      )
    }
  }

  const handleSearch = (value) => {
    setSearch(value)
    setCurrentPage(1)
  }

  const handleDepartmentFilter = (value) => {
    setDepartmentFilter(value)
    setCurrentPage(1)
  }

  const employeeName = (employee) =>
    employee.full_name ||
    employee.name ||
    `${employee.first_name || ''} ${employee.last_name || ''}`.trim()

  return (
    <div className="employees-page">
      <h1>Employee Management</h1>
      <p>Manage your employee records</p>

      <div className="employee-actions">
        <button
          type="button"
          onClick={() => {
            resetForm()
            setShowForm(true)
            setError('')
            setMessage('')
          }}
        >
          + Add Employee
        </button>

        <input
          type="text"
          placeholder="Search by name or department"
          value={search}
          onChange={(e) => handleSearch(e.target.value)}
        />

        <select
          value={departmentFilter}
          onChange={(e) => handleDepartmentFilter(e.target.value)}
        >
          <option value="All">All Departments</option>
          {departments.map(department => (
            <option key={department.id} value={department.id}>
              {department.name}
            </option>
          ))}
        </select>
      </div>

      {message && (
        <p className="success-message" role="status">{message}</p>
      )}

      {error && (
        <div className="error-message" role="alert">
          <p>{error}</p>
          <button type="button" onClick={() => setError('')}>
            Close
          </button>
        </div>
      )}

      {showForm && (
        <form
          className="add-employee-form"
          onSubmit={editingId === null ? handleAddEmployee : handleUpdateEmployee}
        >
          <h2>{editingId === null ? 'Add New Employee' : 'Edit Employee'}</h2>

          <input
            type="text"
            placeholder="Employee Name"
            value={newEmployee.name}
            onChange={(e) =>
              setNewEmployee({ ...newEmployee, name: e.target.value })
            }
            required
          />

          <input
            type="email"
            placeholder="Email Address"
            value={newEmployee.email}
            onChange={(e) =>
              setNewEmployee({ ...newEmployee, email: e.target.value })
            }
            required
          />

          <select
            value={newEmployee.department}
            onChange={(e) =>
              setNewEmployee({ ...newEmployee, department: e.target.value })
            }
            required
          >
            <option value="">Select Department</option>
            {departments.map(department => (
              <option key={department.id} value={department.id}>
                {department.name}
              </option>
            ))}
          </select>

          <select
            value={newEmployee.designation}
            onChange={(e) =>
              setNewEmployee({ ...newEmployee, designation: e.target.value })
            }
            required
          >
            <option value="">Select Designation</option>
            {designations.map(designation => (
              <option key={designation.id} value={designation.id}>
                {designation.title}
              </option>
            ))}
          </select>

          <button type="submit">
            {editingId === null ? 'Save Employee' : 'Update Employee'}
          </button>

          <button type="button" onClick={resetForm}>
            Cancel
          </button>
        </form>
      )}

      {selectedEmployee && (
        <div className="employee-details">
          <h2>Employee Details</h2>
          <p><strong>Employee ID:</strong> {selectedEmployee.employee_code}</p>
          <p><strong>Name:</strong> {employeeName(selectedEmployee)}</p>
          <p><strong>Email:</strong> {selectedEmployee.email}</p>
          <p><strong>Department:</strong> {selectedEmployee.department_name}</p>
          <p><strong>Designation:</strong> {selectedEmployee.designation_name}</p>
          <p><strong>Status:</strong> {selectedEmployee.status}</p>

          <button type="button" onClick={() => setSelectedEmployee(null)}>
            Close Details
          </button>
        </div>
      )}

      {loading ? (
        <p className="loading-message" role="status">
          Loading employees...
        </p>
      ) : (
        <div className="employee-table">
          <table>
            <thead>
              <tr>
                <th>Employee ID</th>
                <th>Name</th>
                <th>Email</th>
                <th>Department</th>
                <th>Designation</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>
              {employees.map(employee => (
                <tr key={employee.id}>
                  <td>{employee.employee_code}</td>
                  <td>{employeeName(employee)}</td>
                  <td>{employee.email}</td>
                  <td>{employee.department_name}</td>
                  <td>{employee.designation_name}</td>
                  <td>{employee.status}</td>
                  <td>
                    <button
                      type="button"
                      onClick={() => setSelectedEmployee(employee)}
                    >
                      View
                    </button>

                    <button
                      type="button"
                      onClick={() => handleEditEmployee(employee)}
                    >
                      Edit
                    </button>

                    {employee.is_active && (
                      <button
                        type="button"
                        onClick={() => deactivateEmployee(employee.id)}
                      >
                        Deactivate
                      </button>
                    )}
                  </td>
                </tr>
              ))}

              {employees.length === 0 && (
                <tr>
                  <td colSpan="7">No employees found.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}

      <div className="pagination">
        <button
          type="button"
          onClick={() => setCurrentPage(page => Math.max(1, page - 1))}
          disabled={currentPage === 1}
        >
          Previous
        </button>

        <span>Page {currentPage} of {totalPages}</span>

        <button
          type="button"
          onClick={() => setCurrentPage(page => Math.min(totalPages, page + 1))}
          disabled={currentPage >= totalPages}
        >
          Next
        </button>
      </div>
    </div>
  )
}

export default Employees
