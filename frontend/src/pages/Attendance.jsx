
import { useState } from "react";
import "./attendance.css";

function Attendance({ role }) {
  const today = new Date().toLocaleDateString("en-CA");

  const [attendance, setAttendance] = useState([
    {
      id: 1,
      employee: "Employee 1",
      date: "2026-12-17",
      checkIn: "09:00 AM",
      checkOut: "05:00 PM",
      status: "Present",
    },
    {
      id: 2,
      employee: "Employee 2",
      date: "2026-12-17",
      checkIn: "09:15 AM",
      checkOut: "-",
      status: "Present",
    },
    {
      id: 3,
      employee: "Employee 3",
      date: "2026-12-17",
      checkIn: "-",
      checkOut: "-",
      status: "Absent",
    },
  ]);

  const [checkInTime, setCheckInTime] = useState("");
  const [checkOutTime, setCheckOutTime] = useState("");
  const [search, setSearch] = useState("");
  const [filterDate, setFilterDate] = useState("");
  const [filterStatus, setFilterStatus] = useState("All");

  const employeeView = role === "Employee";

  const formatTime = (date) =>
    date.toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
    });

  const handleCheckIn = () => {
    if (checkInTime) return;

    const now = new Date();
    setCheckInTime(formatTime(now));

    setAttendance((previous) => [
      {
        id: Date.now(),
        employee: "You",
        date: today,
        checkIn: formatTime(now),
        checkOut: "-",
        status: "Present",
      },
      ...previous,
    ]);
  };

  const handleCheckOut = () => {
    if (!checkInTime || checkOutTime) return;

    const now = new Date();
    const time = formatTime(now);

    setCheckOutTime(time);

    setAttendance((previous) =>
      previous.map((record) =>
        record.employee === "You" && record.date === today
          ? { ...record, checkOut: time }
          : record
      )
    );
  };

  const roleAttendance = employeeView
  ? attendance.filter((record) => record.employee === "You")
  : attendance;

const filteredAttendance = roleAttendance.filter((record) => {
  const matchesSearch = record.employee
    .toLowerCase()
    .includes(search.toLowerCase());

  const matchesDate = !filterDate || record.date === filterDate;

  const matchesStatus =
    filterStatus === "All" || record.status === filterStatus;

  return matchesSearch && matchesDate && matchesStatus;
});


 const presentCount = roleAttendance.filter(
  (record) => record.status === "Present"
).length;

const absentCount = roleAttendance.filter(
  (record) => record.status === "Absent"
).length;

  return (
    <div className="attendance-page">
      <h1>{employeeView ? "My Attendance" : "Attendance Management"}</h1>
      <p>
        {employeeView
          ? "Check in, check out and view your attendance history."
          : "Monitor and manage employee attendance records."}
      </p>

      <p className="attendance-demo-notice">
        Demo data only — backend API integration is pending.
      </p>

      {employeeView ? (
        <div className="attendance-card employee-attendance">
          <h3>Today's Attendance</h3>

          <p>
            Date: <strong>{today}</strong>
          </p>

          <p>
            Check In: <strong>{checkInTime || "Not checked in"}</strong>
          </p>

          <p>
            Check Out: <strong>{checkOutTime || "Not checked out"}</strong>
          </p>

          <div className="attendance-actions">
            <button
              onClick={handleCheckIn}
              disabled={!!checkInTime}
            >
              Check In
            </button>

            <button
              onClick={handleCheckOut}
              disabled={!checkInTime || !!checkOutTime}
            >
              Check Out
            </button>
          </div>
        </div>
      ) : null}

      <div className="attendance-summary">
        <div className="attendance-card">
          <h3>Present</h3>
          <h2>{presentCount}</h2>
        </div>

        <div className="attendance-card">
          <h3>Absent</h3>
          <h2>{absentCount}</h2>
        </div>

        <div className="attendance-card">
          <h3>Total Records</h3>
          <h2>{roleAttendance.length}</h2>
        </div>
      </div>

      <div className="attendance-filters">
        {!employeeView && (
          <input
            type="text"
            placeholder="Search employee..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        )}

        <input
          type="date"
          value={filterDate}
          onChange={(e) => setFilterDate(e.target.value)}
        />

        <select
          value={filterStatus}
          onChange={(e) => setFilterStatus(e.target.value)}
        >
          <option value="All">All Status</option>
          <option value="Present">Present</option>
          <option value="Absent">Absent</option>
        </select>
      </div>

      <div className="attendance-table-container">
        <table>
          <thead>
            <tr>
              {!employeeView && <th>Employee</th>}
              <th>Date</th>
              <th>Check In</th>
              <th>Check Out</th>
              <th>Status</th>
            </tr>
          </thead>

          <tbody>
            {filteredAttendance.length > 0 ? (
              filteredAttendance.map((record) => (
                <tr key={record.id}>
                  {!employeeView && <td>{record.employee}</td>}
                  <td>{record.date}</td>
                  <td>{record.checkIn}</td>
                  <td>{record.checkOut}</td>
                  <td>
                    <span
                      className={`attendance-status ${record.status.toLowerCase()}`}
                    >
                      {record.status}
                    </span>
                  </td>
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan={employeeView ? 4 : 5}>
                  No attendance records found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default Attendance;
