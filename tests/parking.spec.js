import { expect, test } from "@playwright/test";
import { randomUUID } from "node:crypto";

async function createResident(request) {
  const suffix = randomUUID();
  const response = await request.post("/residents/residents/", {
    data: {
      name: "Playwright Test Resident",
      flat_no: "PW-1",
      email: `playwright-${suffix}@example.com`,
      phone: suffix.replaceAll("-", "").slice(0, 15),
      password: "test-password",
    },
  });

  expect(response.status()).toBe(200);
  return response.json();
}

test("serves the frontend and API documentation", async ({ page, request }) => {
  const docsResponse = await request.get("/docs");
  expect(docsResponse.ok()).toBeTruthy();

  await page.goto("/login.html");
  await expect(page.getByRole("heading", { name: "Login" })).toBeVisible();
});

test("shows required-field feedback on the login form", async ({ page }) => {
  await page.goto("/login.html");
  await page.getByRole("button", { name: "Login", exact: true }).click();

  await expect(page.locator("#loginMessage")).toContainText(
    "Please fill all fields!",
  );
});

test("switches the login form between resident and guard roles", async ({
  page,
}) => {
  await page.goto("/login.html");
  await page.getByRole("button", { name: "Guard", exact: true }).click();
  await expect(page.locator("#role")).toHaveValue("guard");

  await page.getByRole("button", { name: "Resident", exact: true }).click();
  await expect(page.locator("#role")).toHaveValue("resident");
});

test("shows required-field feedback on the registration form", async ({
  page,
}) => {
  await page.goto("/register.html");
  await page.getByRole("button", { name: "Register", exact: true }).click();

  await expect(page.locator("#registerMessage")).toContainText(
    "Please fill all required fields!",
  );
});

test("creates a guest parking request and returns it in the parking list", async ({
  request,
}) => {
  const resident = await createResident(request);
  const vehicleNumber = `PW-${randomUUID().slice(0, 8)}`;
  const createResponse = await request.post("/parking/parking/guest", {
    data: {
      resident_id: resident.resident_id,
      vehicle_number: vehicleNumber,
      guest_name: "Playwright Guest",
    },
  });

  expect(createResponse.status()).toBe(200);
  const createdRequest = await createResponse.json();
  expect(createdRequest).toMatchObject({
    resident_id: resident.resident_id,
    vehicle_number: vehicleNumber,
    guest_name: "Playwright Guest",
  });
  expect(createdRequest.request_id).toEqual(expect.any(Number));

  const listResponse = await request.get("/parking/parking/");
  expect(listResponse.ok()).toBeTruthy();
  const parkingRequests = await listResponse.json();
  expect(parkingRequests).toEqual(
    expect.arrayContaining([
      expect.objectContaining({ request_id: createdRequest.request_id }),
    ]),
  );
});

test("rejects a guest parking request with missing required fields", async ({
  request,
}) => {
  const response = await request.post("/parking/parking/guest", {
    data: { vehicle_number: "" },
  });

  expect(response.status()).toBe(422);
});

test("returns a list from the parking endpoint", async ({ request }) => {
  const response = await request.get("/parking/parking/");

  expect(response.ok()).toBeTruthy();
  expect(await response.json()).toEqual(expect.any(Array));
});

test("returns not found for a nonexistent resident", async ({ request }) => {
  const response = await request.get("/residents/residents/99999999");

  expect(response.status()).toBe(404);
});

test("deletes a resident and confirms it can no longer be fetched", async ({
  request,
}) => {
  const resident = await createResident(request);
  const deleteResponse = await request.delete(
    `/residents/residents/${resident.resident_id}`,
  );
  expect(deleteResponse.ok()).toBeTruthy();

  const getResponse = await request.get(
    `/residents/residents/${resident.resident_id}`,
  );
  expect(getResponse.status()).toBe(404);
});
