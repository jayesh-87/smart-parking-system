# Test Plan – Smart Parking System

## Scope
This document defines manual and automated test cases for the Smart Parking
Management System frontend and FastAPI backend.

---

## Manual Test Cases

### TC-01: Open the application
- Endpoint: GET /login.html
- Expected: 200 OK and the login form is displayed

### TC-02: Create a guest parking request
- Endpoint: POST /parking/parking/guest
- Input: `resident_id`, `vehicle_number`, and `guest_name`
- Expected: 200 OK with the created request

### TC-03: Create a guest parking request (Invalid)
- Endpoint: POST /parking/parking/guest
- Input: Missing required fields
- Expected: 422 Validation Error

### TC-04: Fetch All Parking Records
- Endpoint: GET /parking/parking/
- Expected: 200 OK with list response

### TC-05: Fetch a nonexistent resident
- Endpoint: GET /residents/residents/{id}
- Expected: 404 Not Found

### TC-06: Validate the login form
- Action: Submit the login form with empty fields
- Expected: Required-field feedback is shown

### TC-07: Delete a resident
- Endpoints: DELETE and then GET /residents/residents/{id}
- Expected: Delete succeeds and the follow-up GET returns 404

---

## Automated Test Coverage

The Playwright suite in `tests/parking.spec.js` exercises the frontend in Chromium
and calls the FastAPI endpoints to verify status codes, request/response data,
validation failures, parking request listing, and resident deletion.

---

## Tools Used
- Playwright Test
- JavaScript
- GitHub Actions (CI/CD)
