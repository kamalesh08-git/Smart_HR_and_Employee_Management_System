import './dashboard.css'

function Dashboard() {
  return (
    <div className="dashboard">

      <aside className="sidebar">
        <h2>Smart HR</h2>
        <p>Dashboard</p>
        <p>Employees</p>
        <p>Attendance</p>
        <p>Leave Management</p>
        <p>Departments</p>
        <p>Profile</p>
        <p>Logout</p>
      </aside>

      <main className="dashboard-content">
        <div className="topbar">
          <h2>Overview</h2>
          <div className="admin-info">
              <span>HR Admin</span>
              <span className="admin-avatar">A</span>
         </div>
       </div>
        <h1>HR Dashboard</h1>
        <p>Welcome to Smart HR Management System</p>

        <div className="dashboard-cards">
          <div className="dashboard-card">
            <h3>Total Employees</h3>
            <h1>120</h1>
          </div>

          <div className="dashboard-card">
            <h3>Present Today</h3>
            <h1>105</h1>
          </div>

          <div className="dashboard-card">
            <h3>On Leave</h3>
            <h1>15</h1>
          </div>
         </div>  {/* dashboard-cards ends here */}

        <div className="activity-section">
          <h2>Recent Employee Activity</h2>

          <table>
            <thead>
              <tr>
                <th>Employee</th>
                <th>Department</th>
                <th>Status</th>
              </tr>
            </thead>

            <tbody>
              <tr>
                <td>Rahul Kumar</td>
                <td>IT</td>
                <td>Present</td>
              </tr>
              <tr>
                <td>Priya Sharma</td>
                <td>HR</td>
                <td>On Leave</td>
              </tr>
              <tr>
                <td>Arjun Reddy</td>
                <td>Finance</td>
                <td>Present</td>
              </tr>
            </tbody>
          </table>
        </div>
    
      </main>

    </div>
  )
}

export default Dashboard