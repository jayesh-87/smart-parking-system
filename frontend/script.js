const API_URL = "http://127.0.0.1:8000"; // Backend URL

// ------------------- Add Visitor -------------------
function addVisitor() {
    const name = document.getElementById("visitorName").value.trim();
    const phone = document.getElementById("visitorPhone").value.trim();
    const purpose = document.getElementById("visitorPurpose").value.trim();

    if (!name || !phone || !purpose) {
        alert("Please fill all fields!");
        return;
    }

    const data = {
        resident_id: 1, // Hardcoded for demo
        name,
        phone,
        purpose,
        visit_date: new Date().toISOString()
    };

    fetch(`${API_URL}/visitors/visitors/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data)
    })
    .then(res => {
        if (!res.ok) throw new Error(`HTTP error! Status: ${res.status}`);
        return res.json();
    })
    .then(visitor => {
        document.getElementById("addMessage").innerText = `Visitor added successfully! ID: ${visitor.visitor_id}`;
        document.getElementById("visitorName").value = "";
        document.getElementById("visitorPhone").value = "";
        document.getElementById("visitorPurpose").value = "";
    })
    .catch(err => {
        document.getElementById("addMessage").innerText = `Error: ${err}`;
        console.error("Add Visitor Error:", err);
    });
}

// ------------------- Approve Visitor -------------------
async function approveVisitor() {
    const visitorId = document.getElementById("approveId").value.trim();
    if (!visitorId) { alert("Enter Visitor ID!"); return; }

    try {
        const res = await fetch(`${API_URL}/visitors/approve/${visitorId}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" }
        });
        const visitor = await res.json();

        alert(`Visitor ${visitor.name} approved!`);

        // Show QR Code
        const qrImage = document.getElementById("qrImage");
        const downloadBtn = document.getElementById("downloadQrBtn");

        qrImage.src = `data:image/png;base64,${visitor.qr_code}`;
        qrImage.style.display = "block";

        // Update download link
        downloadBtn.href = qrImage.src;
        downloadBtn.style.display = "inline-block";

        document.getElementById("approveId").value = "";

    } catch (err) {
        console.error("Approve Visitor Error:", err);
    }
}

// ------------------- Load Visitor History -------------------
function loadVisitors() {
    fetch(`${API_URL}/visitors/visitors/resident/1`)
    .then(res => {
        if (!res.ok) throw new Error(`HTTP error! Status: ${res.status}`);
        return res.json();
    })
    .then(visitors => {
        const listDiv = document.getElementById("visitorList");
        if (!visitors.length) {
            listDiv.innerHTML = "<p class='text-center'>No visitors found.</p>";
            return;
        }

        // Build Bootstrap table
        let tableHTML = `<table class="table table-striped table-bordered">
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Phone</th>
                    <th>Purpose</th>
                    <th>Status</th>
                    <th>Visit Date</th>
                </tr>
            </thead>
            <tbody>`;

        visitors.forEach(v => {
            tableHTML += `
                <tr>
                    <td>${v.visitor_id}</td>
                    <td>${v.name}</td>
                    <td>${v.phone}</td>
                    <td>${v.purpose}</td>
                    <td>${v.status}</td>
                    <td>${new Date(v.visit_date).toLocaleString()}</td>
                </tr>`;
        });

        tableHTML += `</tbody></table>`;
        listDiv.innerHTML = tableHTML;
    })
    .catch(err => {
        console.error("Load Visitors Error:", err);
        const listDiv = document.getElementById("visitorList");
        listDiv.innerHTML = `<p class="text-danger">Error loading visitors: ${err}</p>`;
    });
}

// ------------------- Event Listeners -------------------
document.getElementById("addVisitorBtn").addEventListener("click", addVisitor);
document.getElementById("approveVisitorBtn").addEventListener("click", approveVisitor);
document.getElementById("loadVisitorsBtn").addEventListener("click", loadVisitors);
