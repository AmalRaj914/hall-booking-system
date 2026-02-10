import React, { useEffect, useState } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";
import "./AdminDashboard.css";

function AdminDashboard() {
  const [bookings, setBookings] = useState([]);
  const [showComplaints, setShowComplaints] = useState(false);
  const [complaints, setComplaints] = useState([]);
  const [reply, setReply] = useState("");
  const [status, setStatus] = useState("Pending");

  const navigate = useNavigate();

  const logout = () => {
    localStorage.clear();
    navigate("/");
  };

  const fetchBookings = async () => {
    const res = await axios.get("http://127.0.0.1:8000/api/admin-bookings/");
    setBookings(res.data);
  };

  const fetchComplaints = async () => {
    const res = await axios.get("http://127.0.0.1:8000/complaints/");
    setComplaints(res.data);
  };

  useEffect(() => {
    fetchBookings();
  }, []);

  const approveBooking = async (id) => {
    await axios.post(`http://127.0.0.1:8000/api/approve-booking/${id}/`);
    alert("Booking Approved");
    fetchBookings();
  };

  const rejectBooking = async (id) => {
    await axios.post(`http://127.0.0.1:8000/api/reject-booking/${id}/`);
    alert("Booking Rejected");
    fetchBookings();
  };

  const handleReply = async (id) => {
    await axios.put(`http://127.0.0.1:8000/reply-complaint/${id}/`, {
      admin_response: reply,
      status: status,
    });

    alert("Reply Sent");
    setReply("");
    setStatus("Pending");
    fetchComplaints();
  };

  return (
    <div className="admin-dashboard">
      {/* 🔹 HEADER */}
      <div className="admin-header">
        <h1 className="admin-title">🛠 Admin Dashboard</h1>
        <button className="logout-btn" onClick={logout}>Logout</button>
      </div>

      <button
        className="toggle-btn"
        onClick={() => {
          setShowComplaints(!showComplaints);
          fetchComplaints();
        }}
      >
        {showComplaints ? "⬅ Back to Bookings" : "📨 View Complaints"}
      </button>

      {!showComplaints && (
        <div className="table-card">
          <h2>Hall Bookings</h2>
          <table>
            <thead>
              <tr>
                <th>Faculty</th>
                <th>Hall</th>
                <th>Date</th>
                <th>Hours</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>
              {bookings.map((b) => (
                <tr key={b.id}>
                  <td>{b.faculty_name}</td>
                  <td>{b.hall}</td>
                  <td>{b.date}</td>
                  <td>{b.hours.join(", ")}</td>
                  <td>
                    <span className={`badge ${b.status.toLowerCase()}`}>
                      {b.status}
                    </span>
                  </td>
                  <td>
                    {b.status === "Pending" && (
                      <>
                        <button
                          className="approve-btn"
                          onClick={() => approveBooking(b.id)}
                        >
                          Approve
                        </button>
                        <button
                          className="reject-btn"
                          onClick={() => rejectBooking(b.id)}
                        >
                          Reject
                        </button>
                      </>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {showComplaints && (
        <div className="complaint-section">
          <h2>Damage Complaints</h2>

          {complaints.map((c) => (
            <div className="complaint-card" key={c.id}>
              <div className="complaint-info">
                <p><b>Hall:</b> {c.hall_name}</p>
                <p><b>Department:</b> {c.department_name}</p>
                <p><b>Description:</b> {c.damage_description}</p>
                <p>
                  <b>Status:</b>{" "}
                  <span className={`badge ${c.status.toLowerCase()}`}>
                    {c.status}
                  </span>
                </p>
              </div>

              <div className="reply-box">
                <textarea
                  placeholder="Type admin response..."
                  value={reply}
                  onChange={(e) => setReply(e.target.value)}
                />

                <select value={status} onChange={(e) => setStatus(e.target.value)}>
                  <option value="Pending">Pending</option>
                  <option value="In Review">In Review</option>
                  <option value="Resolved">Resolved</option>
                </select>

                <button onClick={() => handleReply(c.id)}>Send Reply</button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default AdminDashboard;
