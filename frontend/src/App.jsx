import { useState, useEffect } from "react";
import "./App.css";
import RoleDashboard from "./components/RoleDashboard";
import api from "./api";

function App() {
const [showPassword, setShowPassword] = useState(false);
const [isLoggedIn, setIsLoggedIn] = useState(false);
const [selectedRole, setSelectedRole] = useState("Admin");
const [email, setEmail] = useState("");
const [password, setPassword] = useState("");
useEffect(() => {
  const handleAuthLogout = () => {
    setIsLoggedIn(false);
    setSelectedRole("Admin");
  };

  window.addEventListener("auth:logout", handleAuthLogout);

  return () => {
    window.removeEventListener("auth:logout", handleAuthLogout);
  };
}, []);

const handleSubmit = async (e) => {
  e.preventDefault();

  try {
    const response = await api.post("/auth/login/", {
      email,
      password,
    });

    localStorage.setItem("accessToken", response.data.access);
    localStorage.setItem("refreshToken", response.data.refresh);

    const roleMap = {
      ADMIN: "Admin",
      HR_MANAGER: "HR Manager",
      EMPLOYEE: "Employee",
    };

    const userRole = roleMap[response.data.user.role];

    if (!userRole) {
      alert("Invalid user role received from server.");
      return;
    }

    setSelectedRole(userRole);
    setIsLoggedIn(true);
  } catch (error) {
    alert(
      error.response?.data?.error?.message ||
      "Login failed. Please check your email and password."
    );
  }
};

if (isLoggedIn) {
  return (
    <RoleDashboard
  role={selectedRole}
  onLogout={async () => {
  const accessToken = localStorage.getItem("accessToken");
  const refreshToken = localStorage.getItem("refreshToken");

  try {
    if (accessToken && refreshToken) {
      await api.post(
        "/auth/logout/",
        { refresh: refreshToken },
        {
          headers: {
            Authorization: `Bearer ${accessToken}`,
          },
        }
      );
    }
  } catch (error) {
    console.error("Backend logout failed:", error);
  } finally {
    localStorage.removeItem("accessToken");
    localStorage.removeItem("refreshToken");
    setIsLoggedIn(false);
    setSelectedRole("Admin");
  }
}}
    />
  );
}
return (
    <div className="page">
      <div className="login-container">

        {/* LEFT LOGIN SECTION */}
        <div className="login-section">

          <div className="logo">
            <span>QVETO</span> TECHNOLOGIES
          </div>

          <h1>Welcome to QVETO Technologies</h1>


          <form onSubmit={handleSubmit}>

            

            <div className="form-group">
              <label>Email</label>
              <input
                type="email"
                placeholder="Email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label>Password</label>

              <div className="password-box">
                <input
                  type={showPassword ? "text" : "password"}
                  placeholder="Password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />

                <span onClick={() => setShowPassword(!showPassword)}>
                  {showPassword ? "🙈" : "👁"}
                </span>
              </div>
            </div>


            <button className="login-btn" type="submit">
               Log in
            </button>

          </form>

          <div className="or-divider">or</div>

          <button
            className="google-btn"
            onClick={() => alert("Configure Google OAuth to sign in.")}
          >
            <span className="google-icon">G</span>
            Sign in with Google
          </button>

        </div>

        {/* RIGHT INFORMATION SECTION */}
        <div className="info-section">

          <h2>Smarter HR Starts Here</h2>

          <p>
            Monitor employee performance, manage HR processes,
            and keep teams aligned with a centralized HR dashboard.
          </p>

          <div className="tagline">
            ✨ Support Teams with Better HR Insights ✨
          </div>

          <div className="progress">
            <span></span>
          </div>

          <div className="illustration">
            <svg viewBox="0 0 500 350" width="100%"
              xmlns="http://www.w3.org/2000/svg">

              {/* Background */}
              <path
                d="M0 120 Q30 40 80 100 Q120 30 170 100
                Q220 40 270 100 Q320 30 370 100
                Q420 30 500 110 V350 H0Z"
                fill="#e9d8f5"
                opacity=".7"
              />

              {/* Chairs */}
              <path d="M20 190 Q10 130 75 135 L95 300 H20Z"
                fill="#7450ad"/>
              <path d="M420 140 Q480 125 485 190 L480 300 H425Z"
                fill="#7450ad"/>

              {/* Left person */}
              <circle cx="90" cy="95" r="27" fill="#f2b27e"/>
              <path d="M63 92 Q55 55 95 57 Q120 60 116 95
                L105 80 Q83 72 67 90Z" fill="#211b35"/>

              <path d="M65 130 L110 125 L145 255
                L45 255 L35 175Z" fill="#7042ae"/>

              <path d="M70 160 L145 200 L160 185"
                stroke="#f2b27e" strokeWidth="15"
                fill="none" strokeLinecap="round"/>

              <path d="M65 250 L55 335 H90 L105 250Z"
                fill="#292044"/>
              <path d="M110 250 L120 335 H155 L145 250Z"
                fill="#292044"/>

              {/* Middle person */}
              <circle cx="250" cy="95" r="28" fill="#f4c49a"/>
              <path d="M220 95 Q213 58 250 60 Q285 65 280 98
                L268 78 Q245 73 222 93Z" fill="#242035"/>

              <path d="M220 130 L280 130 L305 255
                L195 255Z" fill="#e6edf6"/>

              <path d="M220 150 L275 150 L280 200
                L220 200Z" fill="#a9bed5"/>

              <path d="M195 250 L205 330 H240 L240 250Z"
                fill="#e9ad0a"/>
              <path d="M255 250 L260 330 H295 L290 250Z"
                fill="#e9ad0a"/>

              {/* Right person */}
              <circle cx="400" cy="95" r="26" fill="#e9aa80"/>
              <path d="M374 95 Q365 60 402 59 Q438 65 426 100
                L416 80 Q395 75 377 95Z" fill="#211b30"/>

              <circle cx="423" cy="63" r="12" fill="#211b30"/>

              <path d="M375 130 L425 130 L445 250
                L350 250Z" fill="#7543af"/>

              <path d="M370 155 L415 155 L415 220
                L370 220Z" fill="none"
                stroke="#d8b9ed" strokeWidth="4"/>

              <path d="M355 250 L350 330 H380 L390 250Z"
                fill="#7543af"/>
              <path d="M405 250 L410 330 H440 L430 250Z"
                fill="#7543af"/>

              {/* Arms */}
              <path d="M280 165 L315 195 L330 185"
                stroke="#f4c49a" strokeWidth="15"
                fill="none" strokeLinecap="round"/>

              <path d="M375 165 L340 195"
                stroke="#e9aa80" strokeWidth="15"
                fill="none" strokeLinecap="round"/>

              {/* Table */}
              <path d="M70 235 H445 L420 255 H85Z" fill="white"/>
              <path d="M85 255 H420 V270 H85Z" fill="#cbddeb"/>

              {/* Laptop */}
              <rect x="135" y="195" width="90" height="48"
                rx="5" fill="#26364c"/>
              <rect x="143" y="202" width="74" height="33"
                rx="3" fill="#18283e"/>
              <circle cx="180" cy="218" r="5" fill="white"/>

              {/* Notebook */}
              <rect x="300" y="220" width="35" height="12"
                rx="2" fill="#e8ae42"/>

            </svg>
          </div>

        </div>
      </div>
    </div>
  );
}

export default App;
