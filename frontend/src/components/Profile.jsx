import React, { useState } from "react";
import "./Profile.css";

function Profile() {
  const [name, setName] = useState("John Doe");
  const [email, setEmail] = useState("john@gmail.com");
  const [phone, setPhone] = useState("9876543210");

  const handleSave = (e) => {
    e.preventDefault();
    alert("Profile updated successfully!");
  };

  return (
    <div className="profile-page">
      <h1>My Profile</h1>

      <form onSubmit={handleSave}>
        <div className="profile-field">
          <label>Full Name</label>
          <input value={name} onChange={(e) => setName(e.target.value)} />
        </div>

        <div className="profile-field">
          <label>Email</label>
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
        </div>

        <div className="profile-field">
          <label>Phone Number</label>
          <input value={phone} onChange={(e) => setPhone(e.target.value)} />
        </div>

        <button type="submit">Save Changes</button>
      </form>
    </div>
  );
}

export default Profile;
