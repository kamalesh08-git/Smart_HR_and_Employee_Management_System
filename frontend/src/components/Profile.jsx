
import { useEffect, useState } from "react";
import api from "../api";
import "./Profile.css";

function Profile() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        setLoading(true);
        setError("");

        const response = await api.get("/auth/me/");
        const user = response.data;

        setName(
          user.full_name ||
          `${user.first_name || ""} ${user.last_name || ""}`.trim()
        );
        setEmail(user.email || "");
        setPhone(user.phone || "");
      } catch (err) {
        setError(
          err.response?.data?.detail ||
          "Unable to load profile details. Please try again."
        );
      } finally {
        setLoading(false);
      }
    };

    fetchProfile();
  }, []);

  const handleSave = async (e) => {
    e.preventDefault();

    try {
      setSaving(true);
      setMessage("");
      setError("");

      const response = await api.patch("/auth/me/", {
        full_name: name.trim(),
        phone: phone.trim(),
      });

      const user = response.data;

      setName(
        user.full_name ||
        `${user.first_name || ""} ${user.last_name || ""}`.trim()
      );
      setEmail(user.email || "");
      setPhone(user.phone || "");

      setMessage("Profile updated successfully!");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to update profile. Please try again."
      );
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="profile-page">
        <h1>My Profile</h1>
        <p>Loading profile details...</p>
      </div>
    );
  }

  return (
    <div className="profile-page">
      <h1>My Profile</h1>

      {message && <p role="status">{message}</p>}
      {error && <p role="alert">{error}</p>}

      <form onSubmit={handleSave}>
        <div className="profile-field">
          <label htmlFor="profile-name">Full Name</label>
          <input
            id="profile-name"
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
          />
        </div>

        <div className="profile-field">
          <label htmlFor="profile-email">Email</label>
          <input
            id="profile-email"
            type="email"
            value={email}
            readOnly
          />
        </div>

        <div className="profile-field">
          <label htmlFor="profile-phone">Phone Number</label>
          <input
            id="profile-phone"
            type="tel"
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
          />
        </div>

        <button type="submit" disabled={saving}>
          {saving ? "Saving..." : "Save Changes"}
        </button>
      </form>
    </div>
  );
}

export default Profile;
