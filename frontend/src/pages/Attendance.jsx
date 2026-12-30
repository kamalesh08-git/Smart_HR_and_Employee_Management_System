import { useCallback, useEffect, useState } from "react";
import api from "../api";
import "./attendance.css";

function Attendance({ role }) {
  const today = new Date().toLocaleDateString("en-CA");
  const employeeView = role === "Employee";

  const [attendance, setAttendance] = useState([]);
  const [summary, setSummary] = useState({
    present: 0,
    absent: 0,
    total_records: 0,
  });

  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [successMessage, setSuccessMessage] = useState("");
  const [errorMessage, setErrorMessage] = useState("");

  const [search, setSearch] = useState("");
  const [filterDate, setFilterDate] = useState("");
  const [filterStatus, setFilterStatus] = useState("All");

  const getAuthConfig = () => {
    const token = localStorage.getItem("accessToken");

    return {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    };
  };

  const loadAttendance = useCallback(async () => {
    try {
      setLoading(true);
      setErrorMessage("");

      const endpoint = employeeView
        ? "/attendance/my-records/"
        : "/attendance/";

      const params = {};

      if (filterDate) params.date = filterDate;
      if (filterStatus !== "All") params.status = filterStatus;

      if (!employeeView && search.trim()) {
        params.search = search.trim();
      }

      const [attendanceResponse, summaryResponse] = await Promise.all([
        api.get(endpoint, {
          ...getAuthConfig(),
          params,
        }),
        api.get("/attendance/summary/", {
          ...getAuthConfig(),
          params,
        }),
      ]);

      const records = Array.isArray(attendanceResponse.data)
        ? attendanceResponse.data
        : attendanceResponse.data.results || [];

      setAttendance(records);
      setSummary(summaryResponse.data);
    } catch (error) {
      console.error("Attendance loading error:", error);

      setErrorMessage(
        error.response?.data?.detail ||
          error.response?.data?.message ||
          "Unable to load attendance records. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }, [employeeView, filterDate, filterStatus, search]);

 useEffect(() => {
  // eslint-disable-next-line react-hooks/set-state-in-effect
  loadAttendance();
}, [loadAttendance]);

  const formatTime = (value) => {
    if (!value) return "-";

    return new Date(value).toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const getTodayRecord = () =>
    attendance.find((record) => record.date === today);

  const todayRecord = employeeView ? getTodayRecord() : null;

  const handleAttendanceAction = async (action) => {
    try {
      setActionLoading(true);
      setSuccessMessage("");
      setErrorMessage("");

      const endpoint =
        action === "check-in"
          ? "/attendance/check-in/"
          : "/attendance/check-out/";

      await api.post(endpoint, {}, getAuthConfig());

      setSuccessMessage(
        action === "check-in"
          ? "Check-in successful!"
          : "Check-out successful!"
      );

      await loadAttendance();
    } catch (error) {
      console.error("Attendance action error:", error);

      setErrorMessage(
        error.response?.data?.message ||
          error.response?.data?.detail ||
          "Attendance action failed. Please try again."
      );
    } finally {
      setActionLoading(false);
    }
  };

  const getStatus = (record) =>
    record.status_display ||
    record.status?.replaceAll("_", " ") ||
    "-";

  const filteredAttendance = attendance.filter((record) => {
    const employeeName = record.employee_name || "";

    const matchesSearch =
      employeeName.toLowerCase().includes(search.toLowerCase()) ||
      (record.employee_code || "")
        .toLowerCase()
        .includes(search.toLowerCase());

    return employeeView || matchesSearch;
  });

  return (
    <div className="attendance-page">
      <h1>{employeeView ? "My Attendance" : "Attendance Management"}</h1>

      <p>
        {employeeView
          ? "Check in, check out and view your attendance history."
          : "Monitor and manage employee attendance records."}
      </p>

      {employeeView && (
        <div className="attendance-card employee-attendance">
          <h3>Today's Attendance</h3>

          <p>
            Date: <strong>{today}</strong>
          </p>

          <p>
            Check In:{" "}
            <strong>
              {formatTime(todayRecord?.check_in_time) === "-"
                ? "Not checked in"
                : formatTime(todayRecord?.check_in_time)}
            </strong>
          </p>

          <p>
            Check Out:{" "}
            <strong>
              {formatTime(todayRecord?.check_out_time) === "-"
                ? "Not checked out"
                : formatTime(todayRecord?.check_out_time)}
            </strong>
          </p>

          <p>
            Working Duration:{" "}
            <strong>{todayRecord?.duration || "-"}</strong>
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
            <button
              onClick={() => handleAttendanceAction("check-in")}
              disabled={actionLoading || !!todayRecord?.check_in_time}
            >
              {actionLoading ? "Please wait..." : "Check In"}
            </button>

            <button
              onClick={() => handleAttendanceAction("check-out")}
              disabled={
                actionLoading ||
                !todayRecord?.check_in_time ||
                !!todayRecord?.check_out_time
              }
            >
              Check Out
            </button>
          </div>
        </div>
      )}

      {!employeeView && errorMessage && (
        <p className="attendance-error" role="alert">
          {errorMessage}
        </p>
      )}

      <div className="attendance-summary">
        <div className="attendance-card">
          <h3>Present</h3>
          <h2>{summary.present ?? 0}</h2>
        </div>

        <div className="attendance-card">
          <h3>Absent</h3>
          <h2>{summary.absent ?? 0}</h2>
        </div>

        <div className="attendance-card">
          <h3>Total Records</h3>
          <h2>{summary.total_records ?? 0}</h2>
        </div>
      </div>

      <div className="attendance-filters">
        {!employeeView && (
          <input
            type="text"
            placeholder="Search employee..."
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />
        )}

        <input
          type="date"
          value={filterDate}
          onChange={(event) => setFilterDate(event.target.value)}
        />

        <select
          value={filterStatus}
          onChange={(event) => setFilterStatus(event.target.value)}
        >
          <option value="All">All Status</option>
          <option value="Present">Present</option>
          <option value="Absent">Absent</option>
          <option value="Half Day">Half Day</option>
          <option value="Late">Late</option>
          <option value="On Leave">On Leave</option>
          <option value="Holiday">Holiday</option>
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
            {loading ? (
              <tr>
                <td colSpan={employeeView ? 5 : 6}>
                  Loading attendance records...
                </td>
              </tr>
            ) : filteredAttendance.length > 0 ? (
              filteredAttendance.map((record) => {
                const status = getStatus(record);
                const statusClass = record.status
                  ?.toLowerCase()
                  .replaceAll("_", "-");

                return (
                  <tr key={record.id}>
                    {!employeeView && (
                      <td>{record.employee_name || "-"}</td>
                    )}
                    <td>{record.date}</td>
                    <td>{formatTime(record.check_in_time)}</td>
                    <td>{formatTime(record.check_out_time)}</td>
                    <td>{record.duration || "-"}</td>
                    <td>
                      <span
                        className={`attendance-status ${statusClass}`}
                      >
                        {status}
                      </span>
                    </td>
                  </tr>
                );
              })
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
