import { useState } from 'react'
import './departments.css'

const initialDepartments = [
  { id: 1, name: 'IT' },
  { id: 2, name: 'HR' },
  { id: 3, name: 'Finance' },
  { id: 4, name: 'Marketing' }
]

function Departments() {
  const [departments, setDepartments] = useState(initialDepartments)
  const [departmentName, setDepartmentName] = useState('')
  const [editingId, setEditingId] = useState(null)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  const resetForm = () => {
    setDepartmentName('')
    setEditingId(null)
    setError('')
    setMessage('')
  }

  const handleSubmit = (e) => {
    e.preventDefault()

    const name = departmentName.trim()

    setError('')
    setMessage('')

    if (name.length < 2) {
      setError('Department name must contain at least 2 characters.')
      return
    }

    const alreadyExists = departments.some(
      department =>
        department.name.toLowerCase() === name.toLowerCase() &&
        department.id !== editingId
    )

    if (alreadyExists) {
      setError('This department already exists.')
      return
    }

    if (editingId === null) {
      const nextId = Math.max(0, ...departments.map(d => d.id)) + 1

      setDepartments(previous => [
        ...previous,
        { id: nextId, name }
      ])

      setMessage('Department added in demo mode.')
    } else {
      setDepartments(previous =>
        previous.map(department =>
          department.id === editingId
            ? { ...department, name }
            : department
        )
      )

      setMessage('Department updated in demo mode.')
    }

    setDepartmentName('')
    setEditingId(null)
  }

  const handleEdit = (department) => {
    setEditingId(department.id)
    setDepartmentName(department.name)
    setError('')
    setMessage('')
  }

  const handleDelete = (id) => {
    const confirmed = window.confirm(
      'Are you sure you want to delete this department?'
    )

    if (confirmed) {
      setDepartments(previous =>
        previous.filter(department => department.id !== id)
      )

      resetForm()
      setMessage('Department deleted in demo mode.')
    }
  }

  return (
    <div className="departments-page">
      <h1>Department Management</h1>

      <p className="department-demo-notice" role="status">
        Demo data only — department changes are not saved to the database.
        Backend API integration is pending.
      </p>

      {error && (
        <p className="department-error" role="alert">
          {error}
        </p>
      )}

      {message && (
        <p className="department-success" role="status">
          {message}
        </p>
      )}

      <form onSubmit={handleSubmit}>
        <label htmlFor="department-name">Department Name</label>

        <input
          id="department-name"
          type="text"
          placeholder="Enter department name"
          value={departmentName}
          onChange={(e) => {
            setDepartmentName(e.target.value)
            setError('')
            setMessage('')
          }}
          maxLength={50}
          required
        />

        <button type="submit">
          {editingId === null ? 'Add Department' : 'Update Department'}
        </button>

        {editingId !== null && (
          <button type="button" onClick={resetForm}>
            Cancel
          </button>
        )}
      </form>

      <h2>Department List ({departments.length})</h2>

      {departments.length === 0 ? (
        <p>No departments available.</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Department ID</th>
              <th>Department Name</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>
            {departments.map(department => (
              <tr key={department.id}>
                <td>DEPT{String(department.id).padStart(3, '0')}</td>
                <td>{department.name}</td>
                <td>
                  <button
                    type="button"
                    onClick={() => handleEdit(department)}
                    aria-label={`Edit ${department.name}`}
                  >
                    Edit
                  </button>

                  <button
                    type="button"
                    onClick={() => handleDelete(department.id)}
                    aria-label={`Delete ${department.name}`}
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}

export default Departments