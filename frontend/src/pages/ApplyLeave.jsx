import { useEffect, useState } from 'react'
import api from '../api'
import './applyLeave.css'

function getAuthConfig() {
  const token = localStorage.getItem('accessToken')

  return {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  }
}

function getList(data) {
  if (Array.isArray(data)) return data
  if (Array.isArray(data?.results)) return data.results
  return []
}

function getErrorMessage(error) {
  const data = error.response?.data

  if (typeof data === 'string') return data

  if (data && typeof data === 'object') {
    return Object.entries(data)
      .map(([field, value]) => {
        const message = Array.isArray(value) ? value.join(' ') : String(value)
        return field === 'detail' ? message : `${field}: ${message}`
      })
      .join(' ')
  }

  return error.message || 'Something went wrong. Please try again.'
}

function getToday() {
  const date = new Date()
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')

  return `${year}-${month}-${day}`
}

function getStatusLabel(status) {
  return String(status || '').charAt(0).toUpperCase() +
    String(status || '').slice(1).toLowerCase()
}

function ApplyLeave() {
  const [leaveType, setLeaveType] = useState('')
  const [fromDate, setFromDate] = useState('')
  const [toDate, setToDate] = useState('')
  const [reason, setReason] = useState('')
  const [message, setMessage] = useState('')
  const [messageType, setMessageType] = useState('success')

  const [leaveTypes, setLeaveTypes] = useState([])
  const [leaveBalances, setLeaveBalances] = useState([])
  const [requests, setRequests] = useState([])

  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [cancellingId, setCancellingId] = useState(null)
  const [loadError, setLoadError] = useState('')

  const today = getToday()

  const loadLeaveData = async (year = new Date().getFullYear()) => {
    setLoadError('')

    try {
      const config = getAuthConfig()

      const [typesResponse, balancesResponse, requestsResponse] =
        await Promise.all([
          api.get('/leaves/types/', config),
          api.get(`/leaves/balances/me/?year=${year}`, config),
          api.get('/leaves/requests/?mine=true', config),
        ])

      const types = getList(typesResponse.data)
      const balances = getList(balancesResponse.data)
      const history = getList(requestsResponse.data)

      setLeaveTypes(types)
      setLeaveBalances(balances)
      setRequests(history)

      setLeaveType((current) => {
        if (current && types.some((type) => String(type.id) === current)) {
          return current
        }

        return types.length ? String(types[0].id) : ''
      })
    } catch (error) {
      setLoadError(getErrorMessage(error))
    } finally {
      setLoading(false)
    }
  }

 useEffect(() => {
  Promise.resolve().then(() => loadLeaveData())
}, [])

  const handleSubmit = async (event) => {
    event.preventDefault()
    setMessage('')
    setSubmitting(true)

    if (toDate < fromDate) {
      setMessageType('error')
      setMessage('To Date cannot be earlier than From Date.')
      setSubmitting(false)
      return
    }

    if (fromDate < today) {
      setMessageType('error')
      setMessage('Please select today or a future date.')
      setSubmitting(false)
      return
    }

    if (!reason.trim()) {
      setMessageType('error')
      setMessage('Please enter a reason for leave.')
      setSubmitting(false)
      return
    }

    try {
      await api.post(
        '/leaves/requests/',
        {
          leave_type: Number(leaveType),
          start_date: fromDate,
          end_date: toDate,
          reason: reason.trim(),
        },
        getAuthConfig()
      )

      setMessageType('success')
      setMessage('Leave application submitted successfully.')

      setFromDate('')
      setToDate('')
      setReason('')

      await loadLeaveData()
    } catch (error) {
      setMessageType('error')
      setMessage(getErrorMessage(error))
    } finally {
      setSubmitting(false)
    }
  }

  const cancelRequest = async (id) => {
    const confirmed = window.confirm(
      'Are you sure you want to cancel this leave request?'
    )

    if (!confirmed) return

    setCancellingId(id)
    setMessage('')

    try {
      await api.post(
        `/leaves/requests/${id}/cancel/`,
        {},
        getAuthConfig()
      )

      setMessageType('success')
      setMessage('Leave request cancelled successfully.')

      await loadLeaveData()
    } catch (error) {
      setMessageType('error')
      setMessage(getErrorMessage(error))
    } finally {
      setCancellingId(null)
    }
  }

  return (
    <div className="apply-leave-page">
      <h1>Apply Leave</h1>
      <p>Submit your leave application and track your requests.</p>

      {loading ? (
        <p role="status">Loading leave information...</p>
      ) : loadError ? (
        <div className="leave-message leave-error" role="alert">
          {loadError}
          <button type="button" onClick={loadLeaveData}>
            Retry
          </button>
        </div>
      ) : (
        <>
          <h2 className="leave-section-title">My Leave Balance</h2>

          <div className="leave-balance-grid">
            {leaveBalances.length === 0 ? (
              <p className="leave-empty-message">
                No leave balance information is available.
              </p>
            ) : (
              leaveBalances.map((leave) => (
                <div className="leave-balance-card" key={leave.id}>
                  <h3>{leave.leave_type_name}</h3>
                  <h2>{leave.remaining_days}</h2>
                  <p>
                    Available days
                    {` · ${leave.used_days} used of ${leave.allocated_days}`}
                  </p>
                </div>
              ))
            )}
          </div>

          <h2 className="leave-section-title">Leave Application Form</h2>

          <form className="leave-form" onSubmit={handleSubmit}>
            <label htmlFor="leaveType">Leave Type</label>
            <select
              id="leaveType"
              value={leaveType}
              onChange={(event) => setLeaveType(event.target.value)}
              required
              disabled={leaveTypes.length === 0 || submitting}
            >
              {leaveTypes.length === 0 ? (
                <option value="">No leave types available</option>
              ) : (
                leaveTypes.map((type) => (
                  <option key={type.id} value={type.id}>
                    {type.name}
                  </option>
                ))
              )}
            </select>

            <label htmlFor="fromDate">From Date</label>
            <input
              id="fromDate"
              type="date"
              value={fromDate}
              min={today}
              onChange={(event) => {
                 const selectedDate = event.target.value
                 setFromDate(selectedDate)
                 loadLeaveData(
                   selectedDate
                      ? Number(selectedDate.slice(0, 4))
                      : new Date().getFullYear()
                 )
               }}
              required
              disabled={submitting}
            />

            <label htmlFor="toDate">To Date</label>
            <input
              id="toDate"
              type="date"
              value={toDate}
              min={fromDate || today}
              onChange={(event) => setToDate(event.target.value)}
              required
              disabled={submitting}
            />

            <label htmlFor="reason">Reason</label>
            <textarea
              id="reason"
              value={reason}
              onChange={(event) => setReason(event.target.value)}
              placeholder="Enter reason for leave"
              required
              disabled={submitting}
            />

            <button
              type="submit"
              disabled={submitting || leaveTypes.length === 0}
            >
              {submitting ? 'Submitting...' : 'Submit Leave Request'}
            </button>

            {message && (
              <p
                className={`leave-message ${messageType === 'error' ? 'leave-error' : ''}`}
                role="status"
              >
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
                  {requests.map((request) => {
                    const status = getStatusLabel(request.status)

                    return (
                      <tr key={request.id}>
                        <td>{request.leave_type_name}</td>
                        <td>{request.start_date}</td>
                        <td>{request.end_date}</td>
                        <td>{request.reason}</td>
                        <td>
                          <span
                            className={`leave-history-status ${status.toLowerCase()}`}
                          >
                            {status}
                          </span>
                        </td>
                        <td>
                          {status === 'Pending' ? (
                            <button
                              type="button"
                              className="cancel-leave-btn"
                              disabled={cancellingId === request.id}
                              onClick={() => cancelRequest(request.id)}
                            >
                              {cancellingId === request.id
                                ? 'Cancelling...'
                                : 'Cancel'}
                            </button>
                          ) : (
                            '—'
                          )}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            )}
          </div>
        </>
      )}
    </div>
  )
}

export default ApplyLeave
