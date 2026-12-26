import { useState } from 'react'
import './designations.css'

const initialDesignations = [
  { id: 1, name: 'Developer' },
  { id: 2, name: 'Tester' },
  { id: 3, name: 'HR Manager' },
  { id: 4, name: 'Accountant' },
  { id: 5, name: 'Team Lead' }
]

function Designations() {
  const [designations, setDesignations] = useState(initialDesignations)
  const [designationName, setDesignationName] = useState('')
  const [editingId, setEditingId] = useState(null)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  const resetForm = () => {
    setDesignationName('')
    setEditingId(null)
    setError('')
    setMessage('')
  }

  const handleSubmit = (e) => {
    e.preventDefault()

    const name = designationName.trim()

    setError('')
    setMessage('')

    if (name.length < 2) {
      setError('Designation name must contain at least 2 characters.')
      return
    }

    const alreadyExists = designations.some(
      designation =>
        designation.name.toLowerCase() === name.toLowerCase() &&
        designation.id !== editingId
    )

    if (alreadyExists) {
      setError('This designation already exists.')
      return
    }

    if (editingId === null) {
      const nextId = Math.max(0, ...designations.map(d => d.id)) + 1

      setDesignations(previous => [
        ...previous,
        { id: nextId, name }
      ])

      setMessage('Designation added in demo mode.')
    } else {
      setDesignations(previous =>
        previous.map(designation =>
          designation.id === editingId
            ? { ...designation, name }
            : designation
        )
      )

      setMessage('Designation updated in demo mode.')
    }

    setDesignationName('')
    setEditingId(null)
  }

  const handleEdit = (designation) => {
    setEditingId(designation.id)
    setDesignationName(designation.name)
    setError('')
    setMessage('')
  }

  const handleDelete = (id) => {
    const confirmed = window.confirm(
      'Are you sure you want to delete this designation?'
    )

    if (confirmed) {
      setDesignations(previous =>
        previous.filter(designation => designation.id !== id)
      )

      resetForm()
      setMessage('Designation deleted in demo mode.')
    }
  }

  return (
    <div className="designations-page">
      <h1>Designation Management</h1>

      <p className="designation-demo-notice" role="status">
        Demo data only — designation changes are not saved to the database.
        Backend API integration is pending.
      </p>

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

        <button type="submit">
          {editingId === null ? 'Add Designation' : 'Update Designation'}
        </button>

        {editingId !== null && (
          <button type="button" onClick={resetForm}>
            Cancel
          </button>
        )}
      </form>

      <h2>Designation List ({designations.length})</h2>

      {designations.length === 0 ? (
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
            {designations.map(designation => (
              <tr key={designation.id}>
                <td>DES{String(designation.id).padStart(3, '0')}</td>
                <td>{designation.name}</td>
                <td>
                  <button
                    type="button"
                    onClick={() => handleEdit(designation)}
                    aria-label={`Edit ${designation.name}`}
                  >
                    Edit
                  </button>

                  <button
                    type="button"
                    onClick={() => handleDelete(designation.id)}
                    aria-label={`Delete ${designation.name}`}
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