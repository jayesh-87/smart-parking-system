const API_URL = "http://127.0.0.1:8000";

// Check-in Visitor
function checkInVisitor() {
    const visitorId = document.getElementById("manualVisitorId").value.trim();
    if (!visitorId) { alert("Enter Visitor ID"); return; }
    fetch(`${API_URL}/guards/guards/checkin/${visitorId}`, { method: "POST" })
    .then(res => res.json())
    .then(data => alert(`Visitor ${data.visitor_id} checked in`))
    .catch(err => console.error(err));
}

// Check-out Visitor
function checkOutVisitor() {
    const visitorId = document.getElementById("manualVisitorId").value.trim();
    if (!visitorId) { alert("Enter Visitor ID"); return; }
    fetch(`${API_URL}/guards/checkout/${visitorId}`, { method: "POST" })
    .then(res => res.json())
    .then(data => alert(`Visitor ${data.visitor_id} checked out`))
    .catch(err => console.error(err));
}

// Load Expected Visitors
function loadExpectedVisitors() {
    fetch(`${API_URL}/guards/guards/expected`)
    .then(res => res.json())
    .then(visitors => {
        const listDiv = document.getElementById("expectedList");
        if (!visitors.length) { listDiv.innerHTML = "<p>No expected visitors.</p>"; return; }

        let tableHTML = `<table class="table table-striped table-bordered">
            <thead><tr><th>ID</th><th>Name</th><th>Purpose</th><th>Status</th></tr></thead><tbody>`;

        visitors.forEach(v => {
            tableHTML += `<tr>
                <td>${v.visitor_id}</td>
                <td>${v.name}</td>
                <td>${v.purpose}</td>
                <td>${v.status}</td>
            </tr>`;
        });

        tableHTML += `</tbody></table>`;
        listDiv.innerHTML = tableHTML;
    })
    .catch(err => console.error(err));
}
