import React, { useState } from 'react'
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

  const handleSubmit = (e) => {
    e.preventDefault()

    const name = designationName.trim()
    if (!name) return

    const alreadyExists = designations.some(
      designation =>
        designation.name.toLowerCase() === name.toLowerCase() &&
        designation.id !== editingId
    )

    if (alreadyExists) {
      alert('This designation already exists.')
      return
    }

    if (editingId === null) {
      const nextId = Math.max(0, ...designations.map(d => d.id)) + 1

      setDesignations(previous => [
        ...previous,
        { id: nextId, name }
      ])
    } else {
      setDesignations(previous =>
        previous.map(designation =>
          designation.id === editingId
            ? { ...designation, name }
            : designation
        )
      )
    }

    setDesignationName('')
    setEditingId(null)
  }

  const handleEdit = (designation) => {
    setEditingId(designation.id)
    setDesignationName(designation.name)
  }

  const handleDelete = (id) => {
    const confirmed = window.confirm(
      'Are you sure you want to delete this designation?'
    )

    if (confirmed) {
      setDesignations(previous =>
        previous.filter(designation => designation.id !== id)
      )
    }
  }

  return (
    <div className="designations-page">
      <h1>Designation Management</h1>

      <form onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Enter designation name"
          value={designationName}
          onChange={(e) => setDesignationName(e.target.value)}
          required
        />

        <button type="submit">
          {editingId === null ? 'Add Designation' : 'Update Designation'}
        </button>

        {editingId !== null && (
          <button
            type="button"
            onClick={() => {
              setEditingId(null)
              setDesignationName('')
            }}
          >
            Cancel
          </button>
        )}
      </form>

      <h2>Designation List</h2>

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
                  >
                    Edit
                  </button>

                  <button
                    type="button"
                    onClick={() => handleDelete(designation.id)}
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
