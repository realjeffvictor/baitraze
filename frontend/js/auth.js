import { apiRequest } from "./api.js";


// ---------------- SIGNUP ----------------
async function signup() {

    const name = document.getElementById("fullname").value;
    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;
    const confirm = document.getElementById("confirmPassword").value;

    if (!name || !email || !password) {
        alert("All fields are required");
        return;
    }

    if (password !== confirm) {
        alert("Passwords do not match");
        return;
    }

    try {
        const res = await apiRequest("/auth/signup", "POST", {
            name,
            email,
            password
        });

        alert("Account created successfully");
        window.location.href = "/login.html";

    } catch (err) {
        alert(err.detail || "Signup failed");
    }
}


// ---------------- LOGIN ----------------
async function login() {

    const email = document.getElementById("loginEmail").value;
    const password = document.getElementById("loginPassword").value;

    if (!email || !password) {
        alert("Fill all fields");
        return;
    }

    try {
        const res = await apiRequest("/auth/login", "POST", {
            email,
            password
        });

        // SAVE TOKEN
        localStorage.setItem("token", res.access_token);

        alert("Login successful");

        window.location.href = "/dashboard.html";

    } catch (err) {
        alert(err.detail || "Login failed");
    }
}