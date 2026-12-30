import { useCallback, useEffect, useState } from 'react'
import api from '../api'
import './departments.css'

function getErrorMessage(error) {
  return (
    error.response?.data?.error?.message ||
    error.response?.data?.detail ||
    error.response?.data?.message ||
    'Something went wrong. Please try again.'
  )
}

function Departments() {
  const [departments, setDepartments] = useState([])
  const [departmentName, setDepartmentName] = useState('')
  const [editingId, setEditingId] = useState(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  const getHeaders = () => {
    const token = localStorage.getItem('accessToken')
    return {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }
  }

  const fetchDepartments = useCallback(async () => {
    setLoading(true)
    setError('')

    try {
      const response = await api.get('/departments/', getHeaders())
      const data = response.data.results || response.data
      setDepartments(Array.isArray(data) ? data : [])
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    api.get('/departments/', getHeaders())
      .then((response) => {
        const data = response.data.results || response.data
        setDepartments(Array.isArray(data) ? data : [])
      })
      .catch((err) => {
        setError(getErrorMessage(err))
      })
      .finally(() => {
        setLoading(false)
      })
  }, [])

  const resetForm = () => {
    setDepartmentName('')
    setEditingId(null)
    setError('')
    setMessage('')
  }

  const handleSubmit = async (e) => {
    e.preventDefault()

    const name = departmentName.trim()

    setError('')
    setMessage('')

    if (name.length < 2) {
      setError('Department name must contain at least 2 characters.')
      return
    }

    setSaving(true)

    try {
      if (editingId === null) {
        await api.post('/departments/', { name }, getHeaders())
        setMessage('Department added successfully.')
      } else {
        await api.patch(`/departments/${editingId}/`, { name }, getHeaders())
        setMessage('Department updated successfully.')
      }

      setDepartmentName('')
      setEditingId(null)
      await fetchDepartments()
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setSaving(false)
    }
  }

  const handleEdit = (department) => {
    setEditingId(department.id)
    setDepartmentName(department.name)
    setError('')
    setMessage('')
  }

  const handleDelete = async (id) => {
    const confirmed = window.confirm(
      'Are you sure you want to delete this department?'
    )

    if (!confirmed) return

    setError('')
    setMessage('')

    try {
      await api.delete(`/departments/${id}/`, getHeaders())
      setMessage('Department deleted successfully.')

      if (editingId === id) {
        resetForm()
      }

      await fetchDepartments()
    } catch (err) {
      setError(getErrorMessage(err))
    }
  }

  return (
    <div className="departments-page">
      <h1>Department Management</h1>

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

        <button type="submit" disabled={saving}>
          {saving
            ? 'Saving...'
            : editingId === null
              ? 'Add Department'
              : 'Update Department'}
        </button>

        {editingId !== null && (
          <button type="button" onClick={resetForm} disabled={saving}>
            Cancel
          </button>
        )}
      </form>

      <h2>Department List ({departments.length})</h2>

      {loading ? (
        <p role="status">Loading departments...</p>
      ) : departments.length === 0 ? (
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
            {departments.map((department) => (
              <tr key={department.id}>
                <td>
                  {department.code ||
                    `DEPT${String(department.id).padStart(3, '0')}`}
                </td>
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

export default Departments;