import { useAuth } from "@clerk/react";
import type { ReactNode } from "react";
import { Navigate, useLocation } from "react-router";

interface RequireAuthProps {
  children: ReactNode;
}

export default function RequireAuth({ children }: RequireAuthProps) {
  const { isLoaded, isSignedIn } = useAuth();
  const location = useLocation();

  if (!isLoaded) {
    return <p className="view-message" role="status">Preparando tu sesión...</p>;
  }
  if (!isSignedIn) {
    const returnUrl = `${location.pathname}${location.search}${location.hash}`;
    return <Navigate to="/sign-in" replace state={{ from: returnUrl }} />;
  }
  return children;
}
