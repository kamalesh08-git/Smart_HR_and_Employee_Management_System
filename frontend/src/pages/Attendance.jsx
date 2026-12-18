
import { useEffect, useState } from "react";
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
      duration: "8h 00m",
      status: "Present",
    },
    {
      id: 2,
      employee: "Employee 2",
      date: "2026-12-17",
      checkIn: "09:15 AM",
      checkOut: "-",
      duration: "In progress",
      status: "Present",
    },
    {
      id: 3,
      employee: "Employee 3",
      date: "2026-12-17",
      checkIn: "-",
      checkOut: "-",
      duration: "-",
      status: "Absent",
    },
  ]);

  const [checkInTime, setCheckInTime] = useState("");
  const [checkOutTime, setCheckOutTime] = useState("");
  const [checkInAt, setCheckInAt] = useState(null);
  const [checkOutAt, setCheckOutAt] = useState(null);
  const [currentTime, setCurrentTime] = useState(new Date());

  const [successMessage, setSuccessMessage] = useState("");
  const [errorMessage, setErrorMessage] = useState("");

  const [search, setSearch] = useState("");
  const [filterDate, setFilterDate] = useState("");
  const [filterStatus, setFilterStatus] = useState("All");

  const employeeView = role === "Employee";

  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentTime(new Date());
    }, 60000);

    return () => clearInterval(interval);
  }, []);

  const formatTime = (date) =>
    date.toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
    });

  const formatDuration = (milliseconds) => {
    const totalMinutes = Math.max(
      0,
      Math.floor(milliseconds / 60000)
    );

    const hours = Math.floor(totalMinutes / 60);
    const minutes = totalMinutes % 60;

    return `${hours}h ${String(minutes).padStart(2, "0")}m`;
  };

  const workingDuration =
    checkInAt
      ? formatDuration(
          (checkOutAt || currentTime).getTime() - checkInAt.getTime()
        )
      : "-";

  const handleCheckIn = () => {
    if (checkInAt) {
      setErrorMessage("You have already checked in today.");
      setSuccessMessage("");
      return;
    }

    const now = new Date();
    const time = formatTime(now);

    setCheckInAt(now);
    setCheckInTime(time);
    setCheckOutTime("");
    setCheckOutAt(null);
    setCurrentTime(now);

    setAttendance((previous) => [
      {
        id: Date.now(),
        employee: "You",
        date: today,
        checkIn: time,
        checkOut: "-",
        duration: "In progress",
        status: "Present",
      },
      ...previous,
    ]);

    setSuccessMessage("Check-in successful!");
    setErrorMessage("");
  };

  const handleCheckOut = () => {
    if (!checkInAt) {
      setErrorMessage("Please check in before checking out.");
      setSuccessMessage("");
      return;
    }

    if (checkOutAt) {
      setErrorMessage("You have already checked out today.");
      setSuccessMessage("");
      return;
    }

    const now = new Date();
    const time = formatTime(now);
    const duration = formatDuration(now.getTime() - checkInAt.getTime());

    setCheckOutAt(now);
    setCheckOutTime(time);
    setCurrentTime(now);

    setAttendance((previous) =>
      previous.map((record) =>
        record.employee === "You" && record.date === today
          ? {
              ...record,
              checkOut: time,
              duration,
            }
          : record
      )
    );

    setSuccessMessage("Check-out successful!");
    setErrorMessage("");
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

      {employeeView && (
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

          <p>
            Working Duration: <strong>{workingDuration}</strong>
          </p>

          {successMessage && (
            <p className="attendance-success" role="status">
              {successMessage}
            </p>
          )}

          {errorMessage && (
            <p className="attendance-error" role="alert">
              {errorMessage}
            </p>
          )}

          <div className="attendance-actions">
            <button onClick={handleCheckIn} disabled={!!checkInAt}>
              Check In
            </button>

            <button
              onClick={handleCheckOut}
              disabled={!checkInAt || !!checkOutAt}
            >
              Check Out
            </button>
          </div>
        </div>
      )}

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
              <th>Working Duration</th>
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
                    {record.employee === "You"
                      ? workingDuration
                      : record.duration}
                  </td>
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
                <td colSpan={employeeView ? 5 : 6}>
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
