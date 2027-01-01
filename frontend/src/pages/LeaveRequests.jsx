import { useCallback, useEffect, useState } from "react";
import api from "../api";
import "./leaveRequests.css";

function getAuthConfig() {
  const token = localStorage.getItem("accessToken");

  return {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  };
}

function getList(data) {
  if (Array.isArray(data)) return data;
  return data?.results || [];
}

function getErrorMessage(error) {
  const data = error.response?.data;

  if (typeof data === "string") return data;

  if (data && typeof data === "object") {
    return Object.values(data)
      .flat()
      .filter(Boolean)
      .join(" ");
  }

  return error.message || "Something went wrong. Please try again.";
}

function LeaveRequests() {
  const [requests, setRequests] = useState([]);
  const [summary, setSummary] = useState({
    pending: 0,
    approved: 0,
    rejected: 0,
    total: 0,
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [actionError, setActionError] = useState("");
  const [processingId, setProcessingId] = useState(null);

  const loadLeaveRequests = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const config = getAuthConfig();

      const [requestsResponse, summaryResponse] = await Promise.all([
        api.get("/leaves/requests/", config),
        api.get("/leaves/summary/", config),
      ]);

      setRequests(getList(requestsResponse.data));

      const data = summaryResponse.data || {};

      setSummary({
        pending: data.pending ?? 0,
        approved: data.approved ?? 0,
        rejected: data.rejected ?? 0,
        total: data.total ?? 0,
      });
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    Promise.resolve().then(() => loadLeaveRequests());
  }, [loadLeaveRequests]);

  const handleApprove = async (request) => {
    const confirmed = window.confirm(
      `Are you sure you want to approve ${request.employee_name}'s ${request.leave_type_name} request?`
    );

    if (!confirmed) return;

    setProcessingId(request.id);
    setActionError("");

    try {
      await api.post(
        `/leaves/requests/${request.id}/approve/`,
        {},
        getAuthConfig()
      );

      await loadLeaveRequests();
    } catch (err) {
      setActionError(getErrorMessage(err));
    } finally {
      setProcessingId(null);
    }
  };

  const handleReject = async (request) => {
    const rejectionReason = window.prompt(
      `Enter the reason for rejecting ${request.employee_name}'s leave request:`
    );

    if (rejectionReason === null) return;

    if (!rejectionReason.trim()) {
      window.alert("Please enter a rejection reason.");
      return;
    }

    const confirmed = window.confirm(
      "Are you sure you want to reject this leave request?"
    );

    if (!confirmed) return;

    setProcessingId(request.id);
    setActionError("");

    try {
      await api.post(
        `/leaves/requests/${request.id}/reject/`,
        { rejection_reason: rejectionReason.trim() },
        getAuthConfig()
      );

      await loadLeaveRequests();
    } catch (err) {
      setActionError(getErrorMessage(err));
    } finally {
      setProcessingId(null);
    }
  };

  return (
    <div className="leave-page">
      <h1>Leave Requests Management</h1>
      <p>Review and manage employee leave requests.</p>

      <div className="leave-summary">
        <div className="leave-card">
          <h3>Pending</h3>
          <h2>{summary.pending}</h2>
        </div>

        <div className="leave-card">
          <h3>Approved</h3>
          <h2>{summary.approved}</h2>
        </div>

        <div className="leave-card">
          <h3>Rejected</h3>
          <h2>{summary.rejected}</h2>
        </div>

        <div className="leave-card">
          <h3>Total Requests</h3>
          <h2>{summary.total}</h2>
        </div>
      </div>

      {actionError && (
        <p className="leave-error" role="alert">
          {actionError}
        </p>
      )}

      {loading ? (
        <p className="leave-empty-message">Loading leave requests...</p>
      ) : error ? (
        <div className="leave-empty-message">
          <p className="leave-error">{error}</p>
          <button type="button" onClick={loadLeaveRequests}>
            Retry
          </button>
        </div>
      ) : requests.length === 0 ? (
        <div className="leave-table-container">
          <p className="leave-empty-message">
            No leave requests are available.
          </p>
        </div>
      ) : (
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
                <th>Rejection Reason</th>
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>
              {requests.map((request) => {
                const status = (
                  request.status_display || request.status || ""
                ).toLowerCase();

                const pending = status === "pending";

                return (
                  <tr key={request.id}>
                    <td>{request.employee_name || "—"}</td>
                    <td>{request.leave_type_name || "—"}</td>
                    <td>{request.start_date || "—"}</td>
                    <td>{request.end_date || "—"}</td>
                    <td>{request.reason || "—"}</td>
                    <td>
                      <span className={`leave-status ${status}`}>
                        {request.status_display || request.status || "Unknown"}
                      </span>
                    </td>
                    <td>
                      {request.rejection_reason ||
                        request.review_comment ||
                        "—"}
                    </td>
                    <td>
                      {pending ? (
                        <div className="leave-actions">
                          <button
                            type="button"
                            className="approve-btn"
                            disabled={processingId === request.id}
                            onClick={() => handleApprove(request)}
                          >
                            {processingId === request.id
                              ? "Processing..."
                              : "Approve"}
                          </button>

                          <button
                            type="button"
                            className="reject-btn"
                            disabled={processingId === request.id}
                            onClick={() => handleReject(request)}
                          >
                            Reject
                          </button>
                        </div>
                      ) : (
                        <span>No action</span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default LeaveRequests;