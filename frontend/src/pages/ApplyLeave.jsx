
import React, { useState } from 'react'
import './applyLeave.css'

function ApplyLeave() {
  const [leaveType, setLeaveType] = useState('Casual Leave')
  const [fromDate, setFromDate] = useState('')
  const [toDate, setToDate] = useState('')
  const [reason, setReason] = useState('')
  const [message, setMessage] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()

    if (toDate < fromDate) {
      setMessage('To Date cannot be earlier than From Date.')
      return
    }

    setMessage('Leave application submitted successfully!')
    setFromDate('')
    setToDate('')
    setReason('')
    setLeaveType('Casual Leave')
  }

  return (
    <div className="apply-leave-page">
      <h1>Apply Leave</h1>
      <p>Submit your leave application below.</p>

      <form className="leave-form" onSubmit={handleSubmit}>
        <label>Leave Type</label>
        <select
          value={leaveType}
          onChange={(e) => setLeaveType(e.target.value)}
        >
          <option>Casual Leave</option>
          <option>Sick Leave</option>
          <option>Earned Leave</option>
          <option>Personal Leave</option>
        </select>

        <label>From Date</label>
        <input
          type="date"
          value={fromDate}
          onChange={(e) => setFromDate(e.target.value)}
          required
        />

        <label>To Date</label>
        <input
          type="date"
          value={toDate}
          onChange={(e) => setToDate(e.target.value)}
          min={fromDate || undefined}
          required
        />

        <label>Reason</label>
        <textarea
          value={reason}
          onChange={(e) => setReason(e.target.value)}
          placeholder="Enter reason for leave"
          required
        />

        <button type="submit">Submit Leave Request</button>

        {message && <p className="leave-message">{message}</p>}
      </form>
    </div>
  )
}

export default ApplyLeave
