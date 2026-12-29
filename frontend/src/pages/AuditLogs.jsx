import { useCallback, useEffect, useState } from 'react'
import api from '../api'
import './auditLogs.css'

function AuditLogs() {
  const [logs, setLogs] = useState([])
  const [action, setAction] = useState('')
  const [entityType, setEntityType] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchLogs = useCallback(async () => {
    const token = localStorage.getItem('accessToken')

    if (!token) {
      setError('Please log in again to view audit logs.')
      setLoading(false)
      return
    }

    setLoading(true)
    setError('')

    try {
      const params = {}
      if (action) params.action = action
      if (entityType) params.entity_type = entityType

      const response = await api.get('/audit-logs/', {
        headers: { Authorization: `Bearer ${token}` },
        params,
      })

      const data = response.data
      setLogs(Array.isArray(data) ? data : data.results || [])
    } catch (err) {
      if (err.response?.status === 401) {
        setError('Your session has expired. Please log in again.')
      } else if (err.response?.status === 403) {
        setError('Access denied. Only administrators can view audit logs.')
      } else {
        setError('Unable to load audit logs. Please try again.')
      }
    } finally {
      setLoading(false)
    }
  }, [action, entityType])

  useEffect(() => {
  const timer = setTimeout(() => {
    fetchLogs()
  }, 0)

  return () => clearTimeout(timer)
}, [fetchLogs])

  return (
    <div className="audit-logs-page">
      <div className="audit-header">
        <div>
          <h1>Audit Logs</h1>
          <p>Review important activities performed in the system.</p>
        </div>
      </div>

      <div className="audit-filters">
        <div>
          <label htmlFor="audit-action">Filter by action</label>
          <select
            id="audit-action"
            value={action}
            onChange={event => setAction(event.target.value)}
          >
            <option value="">All actions</option>
            {[
              'CREATE',
              'UPDATE',
              'DELETE',
              'DEACTIVATE',
              'LOGIN',
              'LOGOUT',
              'PASSWORD_CHANGE',
              'APPROVE',
              'REJECT',
              'PAYROLL_GENERATE',
              'PAYROLL_FINALIZE',
              'PAYROLL_RELEASE',
              'EXPORT',
            ].map(item => (
              <option key={item} value={item}>{item.replaceAll('_', ' ')}</option>
            ))}
          </select>
        </div>

        <div>
          <label htmlFor="audit-entity">Filter by entity type</label>
          <input
            id="audit-entity"
            type="text"
            placeholder="Enter entity type"
            value={entityType}
            onChange={event => setEntityType(event.target.value)}
          />
        </div>

        <button onClick={() => {
          setAction('')
          setEntityType('')
        }}>
          Clear filters
        </button>
      </div>

      {loading ? (
        <p role="status">Loading audit logs...</p>
      ) : error ? (
        <div className="audit-error">
          <p role="alert">{error}</p>
          <button onClick={fetchLogs}>Retry</button>
        </div>
      ) : logs.length === 0 ? (
        <div className="audit-empty">
          <h2>No audit records found</h2>
          <p>There are no records matching your filters.</p>
        </div>
      ) : (
        <div className="audit-table-wrapper">
          <table className="audit-table">
            <thead>
              <tr>
                <th>Action</th>
                <th>Actor</th>
                <th>Entity</th>
                <th>Entity ID</th>
                <th>Date &amp; Time</th>
              </tr>
            </thead>
            <tbody>
              {logs.map(log => (
                <tr key={log.id}>
                  <td>
                    <span className="audit-action">{log.action?.replaceAll('_', ' ')}</span>
                  </td>
                  <td>{log.actor_email || 'System'}</td>
                  <td>{log.entity_type}</td>
                  <td>{log.entity_id || '-'}</td>
                  <td>
                    {log.created_at
                      ? new Date(log.created_at).toLocaleString('en-IN')
                      : '-'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

export default AuditLogs