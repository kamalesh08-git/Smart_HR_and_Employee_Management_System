
import React, { useState } from 'react'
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

  const handleSubmit = (e) => {
    e.preventDefault()

    const name = departmentName.trim()

    if (!name) return
    setError('')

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
    } else {
      setDepartments(previous =>
        previous.map(department =>
          department.id === editingId
            ? { ...department, name }
            : department
        )
      )
    }

    setDepartmentName('')
    setEditingId(null)
  }

  const handleEdit = (department) => {
    setEditingId(department.id)
    setDepartmentName(department.name)
  }

  const handleDelete = (id) => {
    const confirmed = window.confirm(
      'Are you sure you want to delete this department?'
    )

    if (confirmed) {
      setDepartments(previous =>
        previous.filter(department => department.id !== id)
      )
    }
  }

  return (
    <div className="departments-page">
      <h1>Department Management</h1>

     {error && (
      <p className="department-error">{error}</p>
    )}
      <form onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Enter department name"
          value={departmentName}
          onChange={(e) => {
           setDepartmentName(e.target.value)
           setError('')
      }}
          required
        />

        <button type="submit">
          {editingId === null ? 'Add Department' : 'Update Department'}
        </button>

        {editingId !== null && (
          <button
            type="button"
            onClick={() => {
              setEditingId(null)
              setDepartmentName('')
            }}
          >
            Cancel
          </button>
        )}
      </form>

      <h2>Department List</h2>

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
                  >
                    Edit
                  </button>

                  <button
                    type="button"
                    onClick={() => handleDelete(department.id)}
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
