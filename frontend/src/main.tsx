import { ClerkProvider } from "@clerk/react";
import { esES } from "@clerk/localizations";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { Provider } from "react-redux";

import App from "./App";
import { store } from "./store";

const publishableKey = import.meta.env.VITE_CLERK_PUBLISHABLE_KEY;
const root = createRoot(document.getElementById("root")!);

if (!publishableKey) {
  root.render(
    <main className="configuration-error">
      <h1>Configuración incompleta</h1>
      <p>Falta configurar la llave pública de Clerk para iniciar la aplicación.</p>
    </main>,
  );
} else {
  root.render(
    <StrictMode>
      <ClerkProvider
        publishableKey={publishableKey}
        localization={esES}
        appearance={{
          variables: {
            colorPrimary: "#28543d",
            colorBackground: "#fffdf5",
            borderRadius: "0.75rem",
          },
        }}
      >
        <Provider store={store}>
          <App />
        </Provider>
      </ClerkProvider>
    </StrictMode>,
  );
}
