
import React, { useState } from "react";
import "./ChangePassword.css";

function ChangePassword() {
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showCurrentPassword, setShowCurrentPassword] = useState(false);
  const [showNewPassword, setShowNewPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  const handleSubmit = (e) => {
    e.preventDefault();

    if (newPassword.length < 8) {
      alert("New password must contain at least 8 characters.");
      return;
    }

    if (newPassword !== confirmPassword) {
      alert("New password and confirm password do not match.");
      return;
    }

    alert("Password changed successfully!");

    setCurrentPassword("");
    setNewPassword("");
    setConfirmPassword("");
  };

  return (
    <div className="change-password">
      <h1>Change Password</h1>

      <form onSubmit={handleSubmit}>
        <div>
          <label>Current Password</label>
            <div className="password-input">
  <input
    type={showCurrentPassword ? "text" : "password"}
    value={currentPassword}
    onChange={(e) => setCurrentPassword(e.target.value)}
    required
  />
  <button
    type="button"
    onClick={() => setShowCurrentPassword(!showCurrentPassword)}
  >
    {showCurrentPassword ? "🙈" : "👁"}
  </button>
</div>
        </div>

        <div>
          <label>New Password</label>
          <div className="password-input">
  <input
    type={showNewPassword ? "text" : "password"}
    value={newPassword}
    onChange={(e) => setNewPassword(e.target.value)}
    required
  />
  <button
    type="button"
    onClick={() => setShowNewPassword(!showNewPassword)}
  >
    {showNewPassword ? "🙈" : "👁"}
  </button>
</div>
        </div>

        <div>
          <label>Confirm New Password</label>
          <div className="password-input">
  <input
    type={showConfirmPassword ? "text" : "password"}
    value={confirmPassword}
    onChange={(e) => setConfirmPassword(e.target.value)}
    required
  />
  <button
    type="button"
    onClick={() => setShowConfirmPassword(!showConfirmPassword)}
  >
    {showConfirmPassword ? "🙈" : "👁"}
  </button>
</div>
        </div>

        <button type="submit">Update Password</button>
      </form>
    </div>
  );
}

export default ChangePassword;
