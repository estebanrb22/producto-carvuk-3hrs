import { useAuth } from "@clerk/react";
import { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";

import ReceiptCard from "../components/ReceiptCard";
import { loadReceipts } from "../reducers/receiptReducer";
import type { AppDispatch, RootState } from "../store";

export default function ReceiptsView() {
  const dispatch = useDispatch<AppDispatch>();
  const { getToken, userId } = useAuth();
  const {
    history,
    historyError,
    historyRefreshing,
    historyStatus,
  } = useSelector((state: RootState) => state.receipts);
  const hasPending = history.some(
    (receipt) => receipt.issuance.status === "pending",
  );

  useEffect(() => {
    if (!userId || historyStatus !== "idle") return;
    void dispatch(loadReceipts(getToken));
  }, [dispatch, getToken, historyStatus, userId]);

  useEffect(() => {
    if (!hasPending) return;
    const interval = window.setInterval(() => {
      if (
        document.visibilityState === "visible" &&
        !historyRefreshing
      ) {
        void dispatch(loadReceipts(getToken, undefined, true));
      }
    }, 5000);
    return () => window.clearInterval(interval);
  }, [dispatch, getToken, hasPending, historyRefreshing]);

  return (
    <section className="collection-view" aria-labelledby="receipts-title">
      <header className="view-heading history-heading">
        <div>
          <p className="eyebrow">Historial de compras</p>
          <h1 id="receipts-title">Tus boletas, siempre a mano.</h1>
          <p className="description">
            Revisa montos, emisión SII y documentos de tus compras.
          </p>
        </div>
        <button
          className="secondary-action"
          disabled={historyRefreshing}
          type="button"
          onClick={() => void dispatch(loadReceipts(getToken, undefined, true))}
        >
          {historyRefreshing ? "Actualizando..." : "Actualizar"}
        </button>
      </header>

      {(historyStatus === "idle" || historyStatus === "loading") && (
        <p className="view-message" role="status">Cargando tus boletas...</p>
      )}
      {historyStatus === "failed" && (
        <div className="view-message view-message--error" role="alert">
          <p>{historyError ?? "No fue posible cargar las boletas."}</p>
          <button className="text-button" onClick={() => void dispatch(loadReceipts(getToken))}>
            Reintentar
          </button>
        </div>
      )}
      {historyError && history.length > 0 && (
        <p className="inline-error" role="alert">{historyError}</p>
      )}
      {historyStatus === "ready" && history.length === 0 && (
        <div className="empty-state">
          <p className="eyebrow">Aún no hay compras</p>
          <h2>Tu primera boleta aparecerá aquí.</h2>
        </div>
      )}
      {history.length > 0 && (
        <div className="receipt-list">
          {history.map((receipt) => (
            <ReceiptCard key={receipt.id} receipt={receipt} />
          ))}
        </div>
      )}
    </section>
  );
}
