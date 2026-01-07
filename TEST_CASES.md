# Test Plan – Smart Parking System (FastAPI)

## Scope
This document defines manual and automated test cases for the Smart Parking Management System backend.

---

## Manual Test Cases

### TC-01: Health Check API
- Endpoint: GET /health
- Expected: 200 OK
- Result: Application is running

### TC-02: Create Parking Entry (Valid)
- Endpoint: POST /parking
- Input: Valid vehicle data
- Expected: 201 Created

### TC-03: Create Parking Entry (Invalid)
- Endpoint: POST /parking
- Input: Missing required fields
- Expected: 422 Validation Error

### TC-04: Fetch All Parking Records
- Endpoint: GET /parking
- Expected: 200 OK with list response

### TC-05: Fetch Parking by Invalid ID
- Endpoint: GET /parking/{id}
- Expected: 404 Not Found

---

## Automated Test Coverage

- API Status Code Validation
- Request/Response Validation
- Negative Testing
- Integration Testing
- End-to-End Flow Validation

---

## Tools Used
- pytest
- httpx
- FastAPI TestClient
- GitHub Actions (CI/CD)
