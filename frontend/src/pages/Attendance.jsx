
import React, { useState } from "react";
import "./attendance.css";

function Attendance() {
  const [attendance] = useState([
    {
      id: 1,
      date: "2026-12-17",
      checkIn: "09:00 AM",
      checkOut: "05:00 PM",
      status: "Present",
    },
    {
      id: 2,
      date: "2026-12-16",
      checkIn: "09:15 AM",
      checkOut: "05:00 PM",
      status: "Present",
    },
    {
      id: 3,
      date: "2026-12-15",
      checkIn: "-",
      checkOut: "-",
      status: "Absent",
    },
  ]);

  return (
    <div className="attendance-page">
      <h1>Attendance Management</h1>
      <p>View employee attendance records.</p>

      <div className="attendance-summary">
        <div className="attendance-card">
          <h3>Present</h3>
          <h2>{attendance.filter(a => a.status === "Present").length}</h2>
        </div>

        <div className="attendance-card">
          <h3>Absent</h3>
          <h2>{attendance.filter(a => a.status === "Absent").length}</h2>
        </div>

        <div className="attendance-card">
          <h3>Total Records</h3>
          <h2>{attendance.length}</h2>
        </div>
      </div>

      <div className="attendance-table-container">
        <table>
          <thead>
            <tr>
              <th>Date</th>
              <th>Check In</th>
              <th>Check Out</th>
              <th>Status</th>
            </tr>
          </thead>

          <tbody>
            {attendance.map(record => (
              <tr key={record.id}>
                <td>{record.date}</td>
                <td>{record.checkIn}</td>
                <td>{record.checkOut}</td>
                <td>{record.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default Attendance;
