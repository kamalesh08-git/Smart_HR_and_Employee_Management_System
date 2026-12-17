
import React, { useState } from "react";
import "./leaveRequests.css";

function LeaveRequests() {
  const [requests, setRequests] = useState([
    {
      id: 1,
      employee: "Rahul Kumar",
      leaveType: "Casual Leave",
      startDate: "2026-12-20",
      endDate: "2026-12-21",
      reason: "Personal work",
      status: "Pending",
    },
    {
      id: 2,
      employee: "Priya Sharma",
      leaveType: "Sick Leave",
      startDate: "2026-12-18",
      endDate: "2026-12-19",
      reason: "Health issues",
      status: "Approved",
    },
    {
      id: 3,
      employee: "Arjun Reddy",
      leaveType: "Earned Leave",
      startDate: "2026-12-22",
      endDate: "2026-12-24",
      reason: "Family function",
      status: "Pending",
    },
  ]);

  const updateStatus = (id, newStatus) => {
    setRequests((previous) =>
      previous.map((request) =>
        request.id === id
          ? { ...request, status: newStatus }
          : request
      )
    );
  };

  const pending = requests.filter(
    (request) => request.status === "Pending"
  ).length;

  const approved = requests.filter(
    (request) => request.status === "Approved"
  ).length;

  const rejected = requests.filter(
    (request) => request.status === "Rejected"
  ).length;

  return (
    <div className="leave-page">
      <h1>Leave Requests Management</h1>
      <p>Review and manage employee leave requests.</p>

      <div className="leave-summary">
        <div className="leave-card">
          <h3>Pending</h3>
          <h2>{pending}</h2>
        </div>

        <div className="leave-card">
          <h3>Approved</h3>
          <h2>{approved}</h2>
        </div>

        <div className="leave-card">
          <h3>Rejected</h3>
          <h2>{rejected}</h2>
        </div>

        <div className="leave-card">
          <h3>Total Requests</h3>
          <h2>{requests.length}</h2>
        </div>
      </div>

      <div className="leave-table-container">
        <table>
          <thead>
            <tr>
              <th>Employee</th>
              <th>Leave Type</th>
              <th>Start Date</th>
              <th>End Date</th>
              <th>Reason</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>
            {requests.map((request) => (
              <tr key={request.id}>
                <td>{request.employee}</td>
                <td>{request.leaveType}</td>
                <td>{request.startDate}</td>
                <td>{request.endDate}</td>
                <td>{request.reason}</td>
                <td>
                  <span className={`leave-status ${request.status.toLowerCase()}`}>
                    {request.status}
                  </span>
                </td>
                <td>
                  {request.status === "Pending" ? (
                    <div className="leave-actions">
                      <button
                        className="approve-btn"
                        onClick={() => updateStatus(request.id, "Approved")}
                      >
                        Approve
                      </button>

                      <button
                        className="reject-btn"
                        onClick={() => updateStatus(request.id, "Rejected")}
                      >
                        Reject
                      </button>
                    </div>
                  ) : (
                    <span>No action</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default LeaveRequests;
