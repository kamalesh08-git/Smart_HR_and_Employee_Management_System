import { useState, useEffect } from 'react'
import './employees.css'

function Employees() {
  const [employees, setEmployees] = useState([
    { id: 1, name: 'Rahul Kumar', email: 'rahul@gmail.com', department: 'IT', designation: 'Developer', status: 'Active' },
    { id: 2, name: 'Priya Sharma', email: 'priya@gmail.com', department: 'HR', designation: 'HR Manager', status: 'Active' },
    { id: 3, name: 'Arjun Reddy', email: 'arjun@gmail.com', department: 'Finance', designation: 'Accountant', status: 'Active' },
  ])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
 useEffect(() => {
  const timer = setTimeout(() => {
    setLoading(false)
  }, 1000)

  return () => clearTimeout(timer)
}, [])

  const [search, setSearch] = useState('')
  const [departmentFilter, setDepartmentFilter] = useState('All')
  const [currentPage, setCurrentPage] = useState(1)
  const employeesPerPage = 5
  const [showForm, setShowForm] = useState(false)
  const [editingId, setEditingId] = useState(null)
  const [selectedEmployee, setSelectedEmployee] = useState(null)
  const [newEmployee, setNewEmployee] = useState(
    {
      name: '',
      email: '',
      department: '',
      designation: ''
     })

  const filteredEmployees = employees.filter(employee =>
  (
    employee.name.toLowerCase().includes(search.toLowerCase()) ||
    employee.department.toLowerCase().includes(search.toLowerCase())
  ) &&
  (
    departmentFilter === 'All' ||
    employee.department === departmentFilter
  )
)
const indexOfLastEmployee = currentPage * employeesPerPage
const indexOfFirstEmployee = indexOfLastEmployee - employeesPerPage

const currentEmployees = filteredEmployees.slice(
  indexOfFirstEmployee,
  indexOfLastEmployee
)

const totalPages = Math.ceil(filteredEmployees.length / employeesPerPage)
  const deactivateEmployee = (id) => {
    if (window.confirm('Are you sure you want to deactivate this employee?')) {
      setEmployees(previous =>
        previous.map(employee =>
          employee.id === id
            ? { ...employee, status: 'Inactive' }
            : employee
        )
      )
    }
  }

  const handleAddEmployee = (e) => {
  e.preventDefault()
   const emailExists = employees.some(
    employee =>
      employee.email.toLowerCase() ===
      newEmployee.email.trim().toLowerCase()
  )

  if (emailExists) {
    alert('This email address is already registered!')
    return
  }

  const nextId = Math.max(0, ...employees.map(emp => emp.id)) + 1

const employee = {
  id: nextId,
  ...newEmployee,
  status: 'Active'
}

  setEmployees(previous => [...previous, employee])

  setNewEmployee({
    name: '',
    email: '',
    department: '',
    designation: ''
  })

  setShowForm(false)
}
const handleEditEmployee = (employee) => {
  setEditingId(employee.id)

  setNewEmployee({
    name: employee.name,
    email: employee.email,
    department: employee.department,
    designation: employee.designation
  })

  setShowForm(true)
}

const handleUpdateEmployee = (e) => {
  e.preventDefault()

  const emailExists = employees.some(
    employee =>
      employee.id !== editingId &&
      employee.email.toLowerCase() ===
      newEmployee.email.trim().toLowerCase()
  )

  if (emailExists) {
    alert('This email address is already registered!')
    return
  }

  setEmployees(previous =>
    previous.map(employee =>
      employee.id === editingId
        ? { ...employee, ...newEmployee, email: newEmployee.email.trim() }
        : employee
    )
  )

  setEditingId(null)

  setNewEmployee({
    name: '',
    email: '',
    department: '',
    designation: ''
  })

  setShowForm(false)
}


  return (
    <div className="employees-page">
      <h1>Employee Management</h1>
      <p>Manage your employee records</p>

<div className="employee-actions">
  <button
  type="button"
  onClick={() => {
    setEditingId(null);
    setNewEmployee({
      name: '',
      email: '',
      department: '',
      designation: ''
    });
    setShowForm(true);
    setError('');
  }}
>
  + Add Employee
</button>
  <input
    type="text"
    placeholder="Search by name or department"
    value={search}
    onChange={(e) => {
      setSearch(e.target.value)
      setCurrentPage(1)
}}
  />

  <select
    value={departmentFilter}
    onChange={(e) => {
  setDepartmentFilter(e.target.value)
  setCurrentPage(1)
}}
  >
    <option value="All">All Departments</option>
    <option value="IT">IT</option>
    <option value="HR">HR</option>
    <option value="Finance">Finance</option>
    <option value="Marketing">Marketing</option>
  </select>

  <button
  type="button"
  onClick={() => setError('Unable to load employees. Please try again.')}
   >
    Test Error
   </button>
</div>

     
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
      onChange={(e) => setNewEmployee({ ...newEmployee, name: e.target.value })}
      required
    />

    <input
      type="email"
      placeholder="Email Address"
      value={newEmployee.email}
      onChange={(e) => setNewEmployee({ ...newEmployee, email: e.target.value })}
      required
    />

    <input
      type="text"
      placeholder="Department"
      value={newEmployee.department}
      onChange={(e) => setNewEmployee({ ...newEmployee, department: e.target.value })}
      required
    />

    <input
      type="text"
      placeholder="Designation"
      value={newEmployee.designation}
      onChange={(e) => setNewEmployee({ ...newEmployee, designation: e.target.value })}
      required
    />

    <button type="submit">
      {editingId === null ? 'Save Employee' : 'Update Employee'}
    </button>
    <button type="button" onClick={() => setShowForm(false)}>
      Cancel
    </button>
  </form>
)}
   {selectedEmployee && (
  <div className="employee-details">
    <h2>Employee Details</h2>

    <p><strong>Employee ID:</strong> EMP{String(selectedEmployee.id).padStart(3, '0')}</p>
    <p><strong>Name:</strong> {selectedEmployee.name}</p>
    <p><strong>Email:</strong> {selectedEmployee.email}</p>
    <p><strong>Department:</strong> {selectedEmployee.department}</p>
    <p><strong>Designation:</strong> {selectedEmployee.designation}</p>
    <p><strong>Status:</strong> {selectedEmployee.status}</p>

    <button
      type="button"
      onClick={() => setSelectedEmployee(null)}
    >
      Close Details
    </button>
  </div>
)} 
{loading ? (
  <p className="loading-message" role="status">
    Loading employees...
  </p>
) : error ? (
  <div className="error-message" role="alert">
    <p>{error}</p>
    <button
      type="button"
      onClick={() => setError('')}
    >
      Retry
    </button>
  </div>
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
            {currentEmployees.map(employee => (
              <tr key={employee.id}>
                <td>EMP{String(employee.id).padStart(3, '0')}</td>
                <td>{employee.name}</td>
                <td>{employee.email}</td>
                <td>{employee.department}</td>
                <td>{employee.designation}</td>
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

                     {employee.status === 'Active' && (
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
            {filteredEmployees.length === 0 && (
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
          onClick={() => setCurrentPage(currentPage - 1)}
          disabled={currentPage === 1}
        >
          Previous
        </button>

        <span>
          Page {currentPage} of {Math.max(totalPages, 1)}
        </span>

        <button
          onClick={() => setCurrentPage(currentPage + 1)}
          disabled={currentPage === totalPages || totalPages === 0}
        >
          Next
        </button>
      </div>

    </div>
  )
}

export default Employees
