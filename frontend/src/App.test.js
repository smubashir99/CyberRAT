/**
 * CyberRAT v2 — Frontend tests (run with: npm test)
 * Author: Syed Mubashir Ahmed Hashmi (20089221)
 *
 * The backend API is mocked, so these tests run without the Flask server.
 * They check:
 *   1. Route guards: users who are not logged in are sent to the login page.
 *   2. Role-based routes: a viewer cannot open analyst or admin pages.
 *   3. Two-step login: a correct password moves the user to the OTP step.
 */

import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import App from "./App";
import { authAPI } from "./services/api";

// Every API method returns an empty, successful response unless a test says otherwise.
jest.mock("./services/api", () => {
  const emptyData = { data: { results: [], assessments: [], users: [], logs: [], total: 0 } };
  const apiGroup = () =>
    new Proxy({}, {
      get: (target, name) => {
        if (!(name in target)) target[name] = jest.fn(() => Promise.resolve(emptyData));
        return target[name];
      },
    });
  return {
    __esModule:    true,
    default:       apiGroup(),
    authAPI:       apiGroup(),
    assessmentAPI: apiGroup(),
    resultsAPI:    apiGroup(),
    cryptoAPI:     apiGroup(),
    healthCheck:   jest.fn(() => Promise.resolve({ data: { status: "ok" } })),
  };
});

/** Open the app at a given URL. Optionally log in as a user with the given role. */
function openAppAt(path, role = null) {
  localStorage.clear();
  if (role) {
    localStorage.setItem("access_token", "test-token");
    authAPI.me.mockResolvedValue({
      data: { user: { id: 1, email: `${role}@test.ie`, first_name: "Test", last_name: "User", role } },
    });
  }
  window.history.pushState({}, "", path);
  return render(<App />);
}

describe("Route guards (not logged in)", () => {
  test("the home page redirects to the login page", async () => {
    openAppAt("/");
    expect(await screen.findByText(/Step 1 of 2/i)).toBeInTheDocument();
    expect(window.location.pathname).toBe("/login");
  });

  test("an admin page redirects to the login page", async () => {
    openAppAt("/admin/users");
    await waitFor(() => expect(window.location.pathname).toBe("/login"));
  });

  test("the login page has email and password fields", async () => {
    openAppAt("/login");
    expect(await screen.findByText(/Email Address/i)).toBeInTheDocument();
    expect(screen.getByText(/^Password$/i)).toBeInTheDocument();
  });
});

describe("Role-based access control (RBAC)", () => {
  test("a viewer cannot open the admin users page", async () => {
    openAppAt("/admin/users", "viewer");
    await waitFor(() => expect(window.location.pathname).toBe("/dashboard"));
  });

  test("a viewer cannot open the assessment form", async () => {
    openAppAt("/assessment", "viewer");
    await waitFor(() => expect(window.location.pathname).toBe("/dashboard"));
  });

  test("an analyst can open the assessment form", async () => {
    openAppAt("/assessment", "analyst");
    await waitFor(() => expect(authAPI.me).toHaveBeenCalled());
    await waitFor(() => expect(window.location.pathname).toBe("/assessment"));
  });

  test("an admin can open the admin users page", async () => {
    openAppAt("/admin/users", "admin");
    await waitFor(() => expect(authAPI.me).toHaveBeenCalled());
    await waitFor(() => expect(window.location.pathname).toBe("/admin/users"));
  });
});

describe("Two-step login (2FA)", () => {
  test("a correct password moves the user to the OTP step", async () => {
    authAPI.login.mockResolvedValue({
      data: { otp_required: true, user_id: 7, message: "OTP sent to your email." },
    });
    const { container } = openAppAt("/login");
    await screen.findByText(/Step 1 of 2/i);

    await userEvent.type(container.querySelector('input[type="email"]'), "analyst@test.ie");
    await userEvent.type(container.querySelector('input[type="password"]'), "Secure#Pass1");
    await userEvent.click(container.querySelector('button[type="submit"]'));

    expect(authAPI.login).toHaveBeenCalledWith("analyst@test.ie", "Secure#Pass1");
    expect(await screen.findByText(/Step 2 of 2/i)).toBeInTheDocument();
  });
});
