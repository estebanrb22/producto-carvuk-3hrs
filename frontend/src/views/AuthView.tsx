import { SignIn, SignUp } from "@clerk/react";
import { useLocation } from "react-router";

interface AuthViewProps {
  mode: "sign-in" | "sign-up";
}

export default function AuthView({ mode }: AuthViewProps) {
  const isSignIn = mode === "sign-in";
  const location = useLocation();
  const returnUrl =
    typeof location.state === "object" &&
    location.state !== null &&
    "from" in location.state &&
    typeof location.state.from === "string"
      ? location.state.from
      : "/";

  return (
    <section className="auth-view" aria-labelledby="auth-title">
      <div className="auth-intro">
        <p className="eyebrow">Tu compra, a tu nombre</p>
        <h1 id="auth-title">
          {isSignIn ? "Vuelve a tu carrito." : "Crea tu cuenta feliz."}
        </h1>
        <p className="description">
          {isSignIn
            ? "Inicia sesión para finalizar tu compra y revisar tus boletas."
            : "Regístrate para comprar y conservar tu historial de boletas."}
        </p>
      </div>
      <div className="auth-panel">
        {isSignIn ? (
          <SignIn
            fallbackRedirectUrl={returnUrl}
            routing="path"
            path="/sign-in"
            signUpUrl="/sign-up"
          />
        ) : (
          <SignUp
            fallbackRedirectUrl={returnUrl}
            routing="path"
            path="/sign-up"
            signInUrl="/sign-in"
          />
        )}
      </div>
    </section>
  );
}
