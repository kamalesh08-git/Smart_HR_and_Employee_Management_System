
import { useState } from 'react'
import './applyLeave.css'

function ApplyLeave() {
  const [leaveType, setLeaveType] = useState('Casual Leave')
  const [fromDate, setFromDate] = useState('')
  const [toDate, setToDate] = useState('')
  const [reason, setReason] = useState('')
  const [message, setMessage] = useState('')
  const [requests, setRequests] = useState([
    {
      id: 1,
      leaveType: 'Casual Leave',
      startDate: '2026-12-10',
      endDate: '2026-12-11',
      reason: 'Personal work',
      status: 'Pending',
    },
    {
      id: 2,
      leaveType: 'Sick Leave',
      startDate: '2026-12-05',
      endDate: '2026-12-05',
      reason: 'Not feeling well',
      status: 'Approved',
    },
    {
      id: 3,
      leaveType: 'Earned Leave',
      startDate: '2026-11-20',
      endDate: '2026-11-22',
      reason: 'Family function',
      status: 'Rejected',
    },
    {
      id: 4,
      leaveType: 'Personal Leave',
      startDate: '2026-11-10',
      endDate: '2026-11-10',
      reason: 'Personal reason',
      status: 'Cancelled',
    },
  ])

  const leaveBalances = [
    { type: 'Casual Leave', balance: 8 },
    { type: 'Sick Leave', balance: 6 },
    { type: 'Earned Leave', balance: 12 },
  ]

  const today = new Date().toLocaleDateString('en-CA')

  const handleSubmit = (e) => {
    e.preventDefault()
    setMessage('')

    if (toDate < fromDate) {
      setMessage('To Date cannot be earlier than From Date.')
      return
    }

    if (fromDate < today) {
      setMessage('Please select today or a future date.')
      return
    }

    if (!reason.trim()) {
      setMessage('Please enter a reason for leave.')
      return
    }

    const newRequest = {
      id: Date.now(),
      leaveType,
      startDate: fromDate,
      endDate: toDate,
      reason: reason.trim(),
      status: 'Pending',
    }

    setRequests((previous) => [newRequest, ...previous])
    setMessage('Leave application submitted successfully! Demo request only.')

    setFromDate('')
    setToDate('')
    setReason('')
    setLeaveType('Casual Leave')
  }

  const cancelRequest = (id) => {
    const confirmed = window.confirm(
      'Are you sure you want to cancel this leave request?'
    )

    if (confirmed) {
      setRequests((previous) =>
        previous.map((request) =>
          request.id === id
            ? { ...request, status: 'Cancelled' }
            : request
        )
      )
    }
  }

  return (
    <div className="apply-leave-page">
      <h1>Apply Leave</h1>
      <p>Submit your leave application and track your requests.</p>

      <div className="leave-demo-notice">
        Demo data only — leave balances and requests are not connected to the backend.
        Leave balances are illustrative, not confirmed company entitlements.
      </div>

      <h2 className="leave-section-title">My Leave Balance</h2>

      <div className="leave-balance-grid">
        {leaveBalances.map((leave) => (
          <div className="leave-balance-card" key={leave.type}>
            <h3>{leave.type}</h3>
            <h2>{leave.balance}</h2>
            <p>Demo days available</p>
          </div>
        ))}
      </div>

      <h2 className="leave-section-title">Leave Application Form</h2>

      <form className="leave-form" onSubmit={handleSubmit}>
        <label htmlFor="leaveType">Leave Type</label>
        <select
          id="leaveType"
          value={leaveType}
          onChange={(e) => setLeaveType(e.target.value)}
        >
          <option>Casual Leave</option>
          <option>Sick Leave</option>
          <option>Earned Leave</option>
          <option>Personal Leave</option>
        </select>

        <label htmlFor="fromDate">From Date</label>
        <input
          id="fromDate"
          type="date"
          value={fromDate}
          min={today}
          onChange={(e) => setFromDate(e.target.value)}
          required
        />

        <label htmlFor="toDate">To Date</label>
        <input
          id="toDate"
          type="date"
          value={toDate}
          min={fromDate || today}
          onChange={(e) => setToDate(e.target.value)}
          required
        />

        <label htmlFor="reason">Reason</label>
        <textarea
          id="reason"
          value={reason}
          onChange={(e) => setReason(e.target.value)}
          placeholder="Enter reason for leave"
          required
        />

        <button type="submit">Submit Leave Request</button>

        {message && (
          <p className="leave-message" role="status">
            {message}
          </p>
        )}
      </form>

      <h2 className="leave-section-title">My Leave Request History</h2>

      <div className="leave-history-container">
        {requests.length === 0 ? (
          <p className="leave-empty-message">
            You have not submitted any leave requests yet.
          </p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Leave Type</th>
                <th>From Date</th>
                <th>To Date</th>
                <th>Reason</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>
              {requests.map((request) => (
                <tr key={request.id}>
                  <td>{request.leaveType}</td>
                  <td>{request.startDate}</td>
                  <td>{request.endDate}</td>
                  <td>{request.reason}</td>
                  <td>
                    <span className={`leave-history-status ${request.status.toLowerCase()}`}>
                      {request.status}
                    </span>
                  </td>
                  <td>
                    {request.status === 'Pending' ? (
                      <button
                        type="button"
                        className="cancel-leave-btn"
                        onClick={() => cancelRequest(request.id)}
                      >
                        Cancel
                      </button>
                    ) : (
                      '—'
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}

export default ApplyLeave
