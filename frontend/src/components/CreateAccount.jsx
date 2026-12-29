
import { useState } from "react";
import "./CreateAccount.css";

function CreateAccount() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState("Employee");
  const [showPassword, setShowPassword] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    setMessage("");
    setError("");

    if (name.trim().length < 3) {
      setError("Please enter a valid full name (at least 3 characters).");
      return;
    }

    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      setError("Please enter a valid email address.");
      return;
    }

    if (password.length < 8) {
      setError("Password must contain at least 8 characters.");
      return;
    }

    setMessage(
      "Demo validation successful. This account has not been saved because backend integration is pending."
    );

    setName("");
    setEmail("");
    setPassword("");
    setRole("Employee");
  };

  return (
    <div className="create-account">
      <h1>Create New Account</h1>

      <p className="account-demo-notice">
        Demo mode only — account creation will be available after backend API integration.
      </p>

      <form onSubmit={handleSubmit}>
        <div>
          <label htmlFor="account-name">Full Name</label>
          <input
            id="account-name"
            type="text"
            placeholder="Enter full name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
          />
        </div>

        <div>
          <label htmlFor="account-email">Email</label>
          <input
            id="account-email"
            type="email"
            placeholder="Enter email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </div>

        <div>
          <label htmlFor="account-password">Password</label>
          <div className="password-input">
            <input
              id="account-password"
              type={showPassword ? "text" : "password"}
              placeholder="Enter password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              minLength={8}
              required
            />

            <button
              type="button"
              className="password-toggle"
              onClick={() => setShowPassword(!showPassword)}
              aria-label={showPassword ? "Hide password" : "Show password"}
            >
              {showPassword ? "🙈" : "👁️"}
            </button>
          </div>
        </div>

        <div>
          <label htmlFor="account-role">Role</label>
          <select
            id="account-role"
            value={role}
            onChange={(e) => setRole(e.target.value)}
          >
            <option value="Employee">Employee</option>
            <option value="HR Manager">HR Manager</option>
          </select>
        </div>

        {error && (
          <p className="account-error" role="alert">
            {error}
          </p>
        )}

        {message && (
          <p className="account-success" role="status">
            {message}
          </p>
        )}

        <button type="submit">Create Account</button>
      </form>
    </div>
  );
}

export default CreateAccount;