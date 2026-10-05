const API_BASE = "https://baitraze.onrender.com";

// ---------------- API REQUEST WRAPPER ----------------
async function apiRequest(url, method, data = null, token = null) {
    try {
        const res = await fetch(`${API_BASE}${url}`, {
            method: method,
            headers: {
                "Content-Type": "application/json",
                ...(token && { Authorization: `Bearer ${token}` })
            },
            body: data ? JSON.stringify(data) : null
        });

        const result = await res.json();

        if (!res.ok) {
            throw result;
        }

        return result;

    } catch (err) {
        console.error("API ERROR:", err);
        throw err;
    }
}