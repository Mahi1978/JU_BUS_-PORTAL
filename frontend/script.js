/**
 * JU Transport - Smart Portal
 * Full Script.js - Consolidated Version
 */

const API_URL = "http://127.0.0.1:8000/api";

// --- AUTH UTILITIES ---
const getToken = () => localStorage.getItem("token");
const setToken = (token) => localStorage.setItem("token", token);
const clearAuth = () => { 
    localStorage.removeItem("token"); 
    localStorage.removeItem("user"); 
};

function logout() {
    clearAuth();
    window.location.replace("index.html");
}

// --- SHOHOZ SLIDER LOGIC ---
let currentSlide = 0;
let slideInterval;

function showSlide(index) {
    const slides = document.querySelectorAll('.slide');
    if (slides.length === 0) return;

    // Reset currentSlide index for infinite loop
    if (index >= slides.length) currentSlide = 0;
    else if (index < 0) currentSlide = slides.length - 1;
    else currentSlide = index;

    // Transition effect: Remove active from all, add to current
    slides.forEach(s => s.classList.remove('active'));
    slides[currentSlide].classList.add('active');
}

function nextSlide() {
    showSlide(currentSlide + 1);
    startAutoSlide(); // Reset timer on manual click
}

function prevSlide() {
    showSlide(currentSlide - 1);
    startAutoSlide(); // Reset timer on manual click
}

function startAutoSlide() {
    clearInterval(slideInterval);
    slideInterval = setInterval(() => {
        showSlide(currentSlide + 1);
    }, 5000); // Change image every 5 seconds
}

// --- TAB SWITCHING (HOMEPAGE) ---
function switchTab(tab) {
    const loginForm = document.getElementById("loginForm");
    const signupForm = document.getElementById("signupForm");
    const loginTab = document.getElementById("loginTab");
    const signupTab = document.getElementById("signupTab");

    if (tab === "login") {
        loginForm?.classList.add("active");
        signupForm?.classList.remove("active");
        loginTab?.classList.add("active");
        signupTab?.classList.remove("active");
    } else {
        loginForm?.classList.remove("active");
        signupForm?.classList.add("active");
        loginTab?.classList.remove("active");
        signupTab?.classList.add("active");
    }
}

// --- API CORE ---
async function apiCall(endpoint, method = "GET", body = null, requiresAuth = true) {
    const headers = { "Content-Type": "application/json" };
    
    if (requiresAuth) {
        const token = getToken();
        if (!token) {
            window.location.replace("index.html");
            return;
        }
        headers["Authorization"] = "Bearer " + token;
    }

    try {
        const response = await fetch(API_URL + endpoint, {
            method,
            headers,
            body: body ? JSON.stringify(body) : null
        });

        const data = await response.json();

        if (!response.ok) {
            // If token expired, kick user to login
            if (response.status === 401 && !endpoint.includes("/auth/")) {
                clearAuth();
                window.location.replace("index.html");
            }
            throw new Error(data.detail || "API Error");
        }
        return data;
    } catch (error) {
        console.error("API Error:", error);
        throw error;
    }
}

// --- AUTH ACTIONS ---
async function loginUser(event) {
    event.preventDefault();
    const email = document.getElementById("loginEmail").value;
    const password = document.getElementById("loginPassword").value;
    const msg = document.getElementById("loginMessage");

    try {
        const response = await apiCall("/auth/login", "POST", { email, password }, false);
        setToken(response.access_token);
        window.location.replace("dashboard.html");
    } catch (error) {
        if (msg) {
            msg.textContent = "Login failed: " + error.message;
            msg.style.color = "red";
        } else {
            alert("Login failed: " + error.message);
        }
    }
}

async function signupUser(event) {
    event.preventDefault();
    const email = document.getElementById("signupEmail").value;
    const password = document.getElementById("signupPassword").value;
    const role = document.getElementById("signupRole").value;
    const msg = document.getElementById("signupMessage");

    try {
        const response = await apiCall("/auth/signup", "POST", { email, password, role }, false);
        setToken(response.access_token);
        window.location.replace("dashboard.html");
    } catch (error) {
        if (msg) {
            msg.textContent = "Signup failed: " + error.message;
            msg.style.color = "red";
        } else {
            alert("Signup failed: " + error.message);
        }
    }
}

// --- DASHBOARD NAVIGATION ---
function switchSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    
    // Show targeted section
    const target = document.getElementById(sectionId + "Section");
    if (target) {
        target.classList.add('active');
        
        // Trigger specific data loaders
        if (sectionId === 'staff') loadStaff();
        if (sectionId === 'studentBus') loadStudentBuses();
        if (sectionId === 'teacherBus') loadTeacherBuses();
        if (sectionId === 'notifications') loadNotifications();
        if (sectionId === 'complaints') loadMyComplaints();
    }
}

// --- DATA LOADERS (Dashboard Content) ---

async function searchBus() {
    const query = document.getElementById("searchInput").value;
    const resultsDiv = document.getElementById("searchResults");
    if (!query || !resultsDiv) return;

    resultsDiv.innerHTML = "<p>Searching...</p>";
    try {
        const data = await apiCall(`/schedule/search?dest=${encodeURIComponent(query)}`);
        resultsDiv.innerHTML = data.length ? data.map(bus => `
            <div class="bus-card">
                <h3>${bus.destination}</h3>
                <p><strong>Time:</strong> ${bus.departure_time}</p>
                <p><strong>Route:</strong> ${bus.details}</p>
                <p><strong>Driver:</strong> ${bus.driver_name} (${bus.driver_mobile})</p>
            </div>
        `).join('') : "<p>No buses found.</p>";
    } catch (e) { resultsDiv.innerHTML = "<p>Search failed.</p>"; }
}

async function loadStaff() {
    const list = document.getElementById("staffList");
    if (!list) return;
    try {
        const staff = await apiCall("/staff");
        list.innerHTML = staff.map(s => `
            <div class="staff-card">
                <h3>${s.name}</h3>
                <p>Role: ${s.role}</p>
                <p>Phone: ${s.mobile_number}</p>
            </div>
        `).join('');
    } catch (e) { list.innerHTML = "Failed to load staff."; }
}

async function loadStudentBuses() {
    const list = document.getElementById("studentBusList");
    if (!list) return;
    try {
        const buses = await apiCall("/schedule/type/student");
        list.innerHTML = buses.map(b => `
            <div class="bus-card">
                <h3>${b.destination}</h3>
                <p><strong>Time:</strong> ${b.departure_time}</p>
                <p>${b.details}</p>
            </div>`).join('');
    } catch (e) { list.innerHTML = "Failed to load."; }
}

async function loadTeacherBuses() {
    const list = document.getElementById("teacherBusList");
    if (!list) return;
    try {
        const buses = await apiCall("/schedule/type/teacher");
        list.innerHTML = buses.map(b => `
            <div class="bus-card">
                <h3>${b.destination}</h3>
                <p><strong>Time:</strong> ${b.departure_time}</p>
                <p>${b.details}</p>
            </div>`).join('');
    } catch (e) { list.innerHTML = "Failed to load."; }
}

async function loadNotifications() {
    const list = document.getElementById("notificationsList");
    if (!list) return;
    try {
        const data = await apiCall("/notifications");
        list.innerHTML = data.map(n => `
            <div class="notification-item">
                <h4>${n.title}</h4>
                <p>${n.message}</p>
            </div>`).join('');
    } catch (e) { list.innerHTML = "Failed to load."; }
}

async function submitComplaint(event) {
    event.preventDefault();
    const message = document.getElementById("complaintMessage").value;
    try {
        await apiCall("/complaints", "POST", { message });
        document.getElementById("complaintMessage").value = "";
        loadMyComplaints();
        alert("Complaint submitted successfully!");
    } catch (e) { alert("Failed to submit: " + e.message); }
}

async function loadMyComplaints() {
    const list = document.getElementById("complaintsList");
    if (!list) return;
    try {
        const data = await apiCall("/complaints/my");
        list.innerHTML = data.map(c => `
            <div class="complaint-card">
                <p>${c.message}</p>
                <strong>Status: ${c.status}</strong>
            </div>`).join('');
    } catch (e) { list.innerHTML = "Failed to load history."; }
}

// --- INITIALIZATION ---
document.addEventListener("DOMContentLoaded", function() {
    // 1. Homepage Slider Check
    if (document.querySelector('.slide')) {
        showSlide(0);
        startAutoSlide();
    }

    // 2. Dashboard Auth Check
    if (window.location.pathname.includes("dashboard.html")) {
        const token = getToken();
        if (!token) {
            window.location.replace("index.html");
            return;
        }
        // Default load the search section
        switchSection('search');
    }
});