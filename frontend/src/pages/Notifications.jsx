import { useCallback, useEffect, useState } from 'react'
import api from '../api'
import './notifications.css'

function Notifications() {
  const [notifications, setNotifications] = useState([])
  const [filter, setFilter] = useState('all')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [actionLoading, setActionLoading] = useState(false)

  const fetchNotifications = useCallback(async () => {
    const token = localStorage.getItem('accessToken')

    if (!token) {
      setError('Please log in again to view notifications.')
      setLoading(false)
      return
    }

    setLoading(true)
    setError('')

    try {
      const params = filter === 'all' ? {} : { is_read: filter === 'read' }

      const response = await api.get('/notifications/', {
        headers: { Authorization: `Bearer ${token}` },
        params,
      })

      const data = response.data
      setNotifications(Array.isArray(data) ? data : data.results || [])
    } catch (err) {
      if (err.response?.status === 401) {
        setError('Your session has expired. Please log in again.')
      } else {
        setError('Unable to load notifications. Please try again.')
      }
    } finally {
      setLoading(false)
    }
  }, [filter])

  useEffect(() => {
  const timer = setTimeout(() => {
    fetchNotifications()
  }, 0)

  return () => clearTimeout(timer)
}, [fetchNotifications])

  const markAsRead = async (id) => {
    const token = localStorage.getItem('accessToken')
    if (!token) return

    setActionLoading(true)

    try {
      await api.patch(`/notifications/${id}/read/`, {}, {
        headers: { Authorization: `Bearer ${token}` },
      })

      await fetchNotifications()
    } catch {
      setError('Unable to mark notification as read. Please try again.')
    } finally {
      setActionLoading(false)
    }
  }

  const markAllAsRead = async () => {
    const token = localStorage.getItem('accessToken')
    if (!token) return

    setActionLoading(true)

    try {
      await api.post('/notifications/mark-all-read/', {}, {
        headers: { Authorization: `Bearer ${token}` },
      })

      await fetchNotifications()
    } catch {
      setError('Unable to mark all notifications as read.')
    } finally {
      setActionLoading(false)
    }
  }

  const unreadCount = notifications.filter(item => !item.is_read).length

  return (
    <div className="notifications-page">
      <div className="notifications-header">
        <div>
          <h1>Notifications</h1>
          <p>View your latest updates and alerts.</p>
        </div>

        <button
          className="mark-all-button"
          onClick={markAllAsRead}
          disabled={actionLoading || unreadCount === 0}
        >
          Mark all as read
        </button>
      </div>

      <div className="notification-filters">
        {['all', 'unread', 'read'].map(item => (
          <button
            key={item}
            className={filter === item ? 'active' : ''}
            onClick={() => setFilter(item)}
          >
            {item.charAt(0).toUpperCase() + item.slice(1)}
          </button>
        ))}
      </div>

      {loading ? (
        <p role="status">Loading notifications...</p>
      ) : error ? (
        <div>
          <p role="alert">{error}</p>
          <button onClick={fetchNotifications}>Retry</button>
        </div>
      ) : notifications.length === 0 ? (
        <div className="notification-empty">
          <h2>No notifications found</h2>
          <p>You are all caught up!</p>
        </div>
      ) : (
        <div className="notification-list">
          {notifications.map(item => (
            <article
              className={`notification-card ${item.is_read ? 'read' : 'unread'}`}
              key={item.id}
            >
              <div className="notification-card-content">
                <div className="notification-title-row">
                  <h3>{item.title}</h3>
                  {!item.is_read && <span className="unread-label">New</span>}
                </div>

                <p>{item.message}</p>

                <div className="notification-meta">
                  <span>{item.notification_type}</span>
                  <span>
                    {item.created_at
                      ? new Date(item.created_at).toLocaleString('en-IN')
                      : ''}
                  </span>
                </div>
              </div>

              {!item.is_read && (
                <button
                  className="mark-read-button"
                  onClick={() => markAsRead(item.id)}
                  disabled={actionLoading}
                >
                  Mark as read
                </button>
              )}
            </article>
          ))}
        </div>
      )}
    </div>
  )
}

export default Notifications