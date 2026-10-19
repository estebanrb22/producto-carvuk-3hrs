import { Show, UserButton } from "@clerk/react";
import { BrowserRouter, NavLink, Route, Routes } from "react-router";

import "./index.css";
import RequireAuth from "./auth/RequireAuth";
import SessionBoundary from "./auth/SessionBoundary";
import AuthView from "./views/AuthView";
import HomeView from "./views/HomeView";
import NotFoundView from "./views/NotFoundView";
import ReceiptDetailView from "./views/ReceiptDetailView";
import ReceiptsView from "./views/ReceiptsView";
import StatusView from "./views/StatusView";

function navClass({ isActive }: { isActive: boolean }): string {
  return isActive ? "nav-link nav-link--active" : "nav-link";
}

function Header() {
  return (
    <header className="app-header">
      <NavLink className="brand" to="/" aria-label="Carrito Feliz, inicio">
        <span className="brand-mark" aria-hidden="true">CF</span>
        <span>Carrito Feliz</span>
      </NavLink>
      <nav aria-label="Navegación principal">
        <NavLink className={navClass} end to="/">Catálogo</NavLink>
        <Show when="signed-in">
          <NavLink className={navClass} to="/receipts">Mis boletas</NavLink>
        </Show>
      </nav>
      <div className="auth-actions">
        <Show when="signed-out">
          <NavLink className="auth-link" to="/sign-in">Iniciar sesión</NavLink>
          <NavLink className="auth-link auth-link--primary" to="/sign-up">
            Crear cuenta
          </NavLink>
        </Show>
        <Show when="signed-in">
          <span className="session-label">Mi cuenta</span>
          <UserButton />
        </Show>
      </div>
    </header>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <div className="app-shell">
        <a className="skip-link" href="#main-content">Ir al contenido</a>
        <Header />
        <SessionBoundary />
        <main className="page" id="main-content">
          <Routes>
            <Route path="/" element={<HomeView />} />
            <Route path="/sign-in/*" element={<AuthView mode="sign-in" />} />
            <Route path="/sign-up/*" element={<AuthView mode="sign-up" />} />
            <Route
              path="/receipts"
              element={<RequireAuth><ReceiptsView /></RequireAuth>}
            />
            <Route
              path="/receipts/:receiptId"
              element={<RequireAuth><ReceiptDetailView /></RequireAuth>}
            />
            <Route path="/status" element={<StatusView />} />
            <Route path="*" element={<NotFoundView />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}
