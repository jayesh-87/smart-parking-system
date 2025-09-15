const API_URL = "http://127.0.0.1:8000";

// Show/hide resident-only field
const roleSelect = document.getElementById("role");
const residentField = document.querySelector(".resident-field");

roleSelect.addEventListener("change", () => {
    residentField.style.display = (roleSelect.value === "resident") ? "block" : "none";
});

// Handle registration
document.getElementById("registerBtn").addEventListener("click", async () => {
    const role = roleSelect.value;
    const name = document.getElementById("name").value.trim();
    const email = document.getElementById("email").value.trim();
    const phone = document.getElementById("phone").value.trim();
    const password = document.getElementById("password").value.trim();
    const flatNo = (role === "resident") ? document.getElementById("flatNo").value.trim() : undefined;

    // Validate input
    if (!name || !email || !phone || !password || (role === "resident" && !flatNo)) {
        document.getElementById("registerMessage").innerHTML =
            `<span class="text-danger">Please fill all required fields!</span>`;
        return;
    }

    let data = {};
    let endpoint = "";

    if (role === "resident") {
        data = { name, flat_no: flatNo, email, phone, password };
        endpoint = `${API_URL}/residents/residents/`;
    } else {
        data = { name, email, phone, password };
        endpoint = `${API_URL}/guards/guards/`;
    }

    try {
        const res = await fetch(endpoint, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data)
        });

        if (!res.ok) {
            const errorText = await res.text();
            throw new Error(errorText || "Registration failed");
        }

        const user = await res.json();
        document.getElementById("registerMessage").innerHTML =
            `<span class="text-success">${role.charAt(0).toUpperCase() + role.slice(1)} registered successfully! Redirecting to login...</span>`;
        
        setTimeout(() => { window.location.href = "login.html"; }, 1500);

    } catch (err) {
        document.getElementById("registerMessage").innerHTML =
            `<span class="text-danger">${err.message}</span>`;
        console.error("Registration error:", err);
    }
});
