import React, { useState, useEffect } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";
import "./LibrarianDashboard.css";

function LibrarianDashboard() {
  const [showForm, setShowForm] = useState(false);
  const [complaints, setComplaints] = useState([]);
  const [selectedId, setSelectedId] = useState(null);

  const [hallName, setHallName] = useState("");
  const [departmentName, setDepartmentName] = useState("");
  const [description, setDescription] = useState("");

  const navigate = useNavigate();

  const librarianId = 1; // later replace with logged-in librarian id

  const logout = () => {
    localStorage.clear();
    navigate("/");
  };

  useEffect(() => {
    fetchComplaints();
  }, []);

  const fetchComplaints = async () => {
    const res = await axios.get(
      `http://127.0.0.1:8000/librarian-complaints/${librarianId}/`
    );
    setComplaints(res.data);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    await axios.post("http://127.0.0.1:8000/send-complaint/", {
      librarian: librarianId,
      hall_name: hallName,
      department_name: departmentName,
      damage_description: description,
    });

    alert("Complaint Sent Successfully!");

    setHallName("");
    setDepartmentName("");
    setDescription("");
    setShowForm(false);

    fetchComplaints();
  };

  return (
    <div className="dashboard-container">

      {/* TOP BAR */}
      <div className="top-bar">
        <h1 className="dashboard-title">📚 Librarian Dashboard</h1>
        <button className="logout-btn" onClick={logout}>Logout</button>
      </div>

      <button className="raise-btn" onClick={() => setShowForm(!showForm)}>
        {showForm ? "Close Complaint Form" : "➕ Raise Complaint"}
      </button>

      {showForm && (
        <div className="form-card">
          <h3>Raise Damage Complaint</h3>
          <form onSubmit={handleSubmit}>
            <input
              type="text"
              placeholder="Hall Name"
              value={hallName}
              onChange={(e) => setHallName(e.target.value)}
              required
            />

            <input
              type="text"
              placeholder="Department Name"
              value={departmentName}
              onChange={(e) => setDepartmentName(e.target.value)}
              required
            />

            <textarea
              placeholder="Damage Description"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              required
            ></textarea>

            <button type="submit" className="submit-btn">
              Send Complaint
            </button>
          </form>
        </div>
      )}

      <h2 className="section-title">📋 My Complaints</h2>

      <div className="complaint-grid">
        {complaints.map((c) => (
          <div key={c.id} className="complaint-card">
            <p><b>Hall:</b> {c.hall_name}</p>
            <p><b>Department:</b> {c.department_name}</p>
            <p>
              <b>Status:</b>{" "}
              <span className={`status ${c.status.toLowerCase()}`}>
                {c.status}
              </span>
            </p>

            <button
              className="view-btn"
              onClick={() =>
                setSelectedId(selectedId === c.id ? null : c.id)
              }
            >
              {selectedId === c.id
                ? "Hide Admin Response"
                : "View Admin Response"}
            </button>

            {selectedId === c.id && (
              <div className="admin-response">
                {c.admin_response ? (
                  <p><b>Admin Reply:</b> {c.admin_response}</p>
                ) : (
                  <p className="waiting">Waiting for admin response...</p>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export default LibrarianDashboard;
