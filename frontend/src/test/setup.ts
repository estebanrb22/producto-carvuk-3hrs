import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach, vi } from "vitest";

const clerkMocks = vi.hoisted(() => ({
  getToken: vi.fn(async () => "test-session-token"),
}));

afterEach(() => cleanup());

vi.mock("@clerk/react", () => ({
  ClerkProvider: ({ children }: { children: unknown }) => children,
  Show: ({ children, when }: { children: unknown; when: string }) =>
    when === "signed-in" ? children : null,
  SignIn: () => null,
  SignUp: () => null,
  UserButton: () => null,
  useAuth: () => ({
    getToken: clerkMocks.getToken,
    isLoaded: true,
    isSignedIn: true,
    userId: "user_test",
  }),
  useUser: () => ({ user: { id: "user_test" } }),
}));
