import { useCallback, useEffect, useState } from 'react'
import api from '../api'
import './designations.css'

function getErrorMessage(error) {
  return (
    error.response?.data?.error?.message ||
    error.response?.data?.detail ||
    error.response?.data?.message ||
    'Something went wrong. Please try again.'
  )
}

function Designations() {
  const [designations, setDesignations] = useState([])
  const [designationName, setDesignationName] = useState('')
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

  const fetchDesignations = useCallback(async () => {
    setLoading(true)
    setError('')

    try {
      const response = await api.get('/designations/', getHeaders())
      const data = response.data.results || response.data
      setDesignations(Array.isArray(data) ? data : [])
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    api.get('/designations/', getHeaders())
      .then((response) => {
        const data = response.data.results || response.data
        setDesignations(Array.isArray(data) ? data : [])
      })
      .catch((err) => {
        setError(getErrorMessage(err))
      })
      .finally(() => {
        setLoading(false)
      })
  }, [])

  const resetForm = () => {
    setDesignationName('')
    setEditingId(null)
    setError('')
    setMessage('')
  }

  const handleSubmit = async (e) => {
    e.preventDefault()

    const name = designationName.trim()

    setError('')
    setMessage('')

    if (name.length < 2) {
      setError('Designation name must contain at least 2 characters.')
      return
    }

    setSaving(true)

    try {
      if (editingId === null) {
        await api.post('/designations/', { title: name }, getHeaders())
        setMessage('Designation added successfully.')
      } else {
        await api.patch(
          `/designations/${editingId}/`,
          { title: name },
          getHeaders()
        )
        setMessage('Designation updated successfully.')
      }

      setDesignationName('')
      setEditingId(null)
      await fetchDesignations()
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setSaving(false)
    }
  }

  const handleEdit = (designation) => {
    setEditingId(designation.id)
    setDesignationName(designation.title || designation.name)
    setError('')
    setMessage('')
  }

  const handleDelete = async (id) => {
    const confirmed = window.confirm(
      'Are you sure you want to delete this designation?'
    )

    if (!confirmed) return

    setError('')
    setMessage('')

    try {
      await api.delete(`/designations/${id}/`, getHeaders())
      setMessage('Designation deleted successfully.')

      if (editingId === id) {
        resetForm()
      }

      await fetchDesignations()
    } catch (err) {
      setError(getErrorMessage(err))
    }
  }

  return (
    <div className="designations-page">
      <h1>Designation Management</h1>

      {error && (
        <p className="designation-error" role="alert">
          {error}
        </p>
      )}

      {message && (
        <p className="designation-success" role="status">
          {message}
        </p>
      )}

      <form onSubmit={handleSubmit}>
        <label htmlFor="designation-name">Designation Name</label>

        <input
          id="designation-name"
          type="text"
          placeholder="Enter designation name"
          value={designationName}
          onChange={(e) => {
            setDesignationName(e.target.value)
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
              ? 'Add Designation'
              : 'Update Designation'}
        </button>

        {editingId !== null && (
          <button type="button" onClick={resetForm} disabled={saving}>
            Cancel
          </button>
        )}
      </form>

      <h2>Designation List ({designations.length})</h2>

      {loading ? (
        <p role="status">Loading designations...</p>
      ) : designations.length === 0 ? (
        <p>No designations available.</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Designation ID</th>
              <th>Designation Name</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>
            {designations.map((designation) => (
              <tr key={designation.id}>
                <td>
                  {designation.code ||
                    `DES${String(designation.id).padStart(3, '0')}`}
                </td>
                <td>{designation.title || designation.name}</td>
                <td>
                  <button
                    type="button"
                    onClick={() => handleEdit(designation)}
                    aria-label={`Edit ${designation.title || designation.name}`}
                  >
                    Edit
                  </button>

                  <button
                    type="button"
                    onClick={() => handleDelete(designation.id)}
                    aria-label={`Delete ${designation.title || designation.name}`}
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

export default Designations
