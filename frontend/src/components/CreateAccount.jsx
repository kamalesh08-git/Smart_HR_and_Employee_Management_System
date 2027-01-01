import { useState } from "react";
import api from "../api";
import "./CreateAccount.css";

function CreateAccount() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState("EMPLOYEE");
  const [showPassword, setShowPassword] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage("");
    setError("");

    const trimmedName = name.trim();
    const nameParts = trimmedName.split(/\s+/);

    if (trimmedName.length < 3) {
      setError("Please enter a valid full name (at least 3 characters).");
      return;
    }

    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim())) {
      setError("Please enter a valid email address.");
      return;
    }

    if (password.length < 8) {
      setError("Password must contain at least 8 characters.");
      return;
    }

    const token = localStorage.getItem("accessToken");

    if (!token) {
      setError("Your session has expired. Please log in again.");
      return;
    }

    const firstName = nameParts[0];
    const lastName = nameParts.slice(1).join(" ");

    setLoading(true);

    try {
      await api.post(
        "/users/",
        {
          first_name: firstName,
          last_name: lastName,
          email: email.trim().toLowerCase(),
          password,
          role,
          is_active: true,
        },
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      setMessage("User account created successfully.");

      setName("");
      setEmail("");
      setPassword("");
      setRole("EMPLOYEE");
      setShowPassword(false);
    } catch (err) {
      const responseData = err.response?.data;

      if (responseData && typeof responseData === "object") {
        const messages = Object.entries(responseData)
          .map(([field, value]) => {
            const detail = Array.isArray(value)
              ? value.join(" ")
              : typeof value === "string"
                ? value
                : JSON.stringify(value);

            return `${field}: ${detail}`;
          })
          .join(" ");

        setError(messages || "Unable to create account.");
      } else {
        setError("Unable to create account. Please check your connection and try again.");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="create-account">
      <h1>Create New Account</h1>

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
            <option value="EMPLOYEE">Employee</option>
            <option value="HR_MANAGER">HR Manager</option>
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

        <button type="submit" disabled={loading}>
          {loading ? "Creating Account..." : "Create Account"}
        </button>
      </form>
    </div>
  );
}

export default CreateAccount;
