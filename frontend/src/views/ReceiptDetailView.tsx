import { useAuth } from "@clerk/react";
import { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { Link, useParams } from "react-router";

import IssuanceStatus from "../components/IssuanceStatus";
import { loadReceipt } from "../reducers/receiptReducer";
import type { AppDispatch, RootState } from "../store";
import { formatClp, formatReceiptDate } from "../utils/format";

export default function ReceiptDetailView() {
  const dispatch = useDispatch<AppDispatch>();
  const { getToken, userId } = useAuth();
  const { receiptId } = useParams();
  const validId = Boolean(receiptId && /^\d+$/.test(receiptId));
  const id = validId ? Number(receiptId) : 0;
  const {
    detail,
    detailError,
    detailReceiptId,
    detailRefreshing,
    detailStatus,
  } = useSelector((state: RootState) => state.receipts);

  useEffect(() => {
    if (!userId || !validId || id < 1) return;
    if (detailStatus !== "idle" && detailReceiptId === id) return;
    void dispatch(loadReceipt(id, getToken));
  }, [detailReceiptId, detailStatus, dispatch, getToken, id, userId, validId]);

  useEffect(() => {
    if (!detail || detail.id !== id || detail.issuance.status !== "pending") return;
    const interval = window.setInterval(() => {
      if (document.visibilityState === "visible" && !detailRefreshing) {
        void dispatch(loadReceipt(id, getToken, undefined, true));
      }
    }, 5000);
    return () => window.clearInterval(interval);
  }, [detail, detailRefreshing, dispatch, getToken, id]);

  if (!validId || id < 1) {
    return (
      <section className="content-card" aria-labelledby="invalid-receipt-title">
        <h1 id="invalid-receipt-title">Boleta inválida.</h1>
        <p className="description"><Link to="/receipts">Volver a mis boletas</Link></p>
      </section>
    );
  }

  return (
    <section className="collection-view receipt-detail" aria-labelledby="receipt-title">
      <Link className="back-link" to="/receipts">← Volver a mis boletas</Link>
      <h1 className="visually-hidden" id="receipt-title">Detalle de boleta #{id}</h1>
      {(detailStatus === "idle" || detailStatus === "loading") && (
        <p className="view-message" role="status">Cargando boleta...</p>
      )}
      {detailStatus === "failed" && (
        <div className="view-message view-message--error" role="alert">
          <p>{detailError ?? "No fue posible cargar la boleta."}</p>
          <button className="text-button" onClick={() => void dispatch(loadReceipt(id, getToken))}>
            Reintentar
          </button>
        </div>
      )}
      {detailStatus === "ready" && detail && detail.id === id && (
        <article className="receipt-sheet">
          <header className="receipt-sheet__header">
            <div>
              <p className="eyebrow">Compra registrada</p>
              <h2>Boleta #{detail.id}</h2>
              <time dateTime={detail.created_at}>{formatReceiptDate(detail.created_at)}</time>
            </div>
            <IssuanceStatus issuance={detail.issuance} showDocument />
          </header>
          <ul className="receipt-lines">
            {detail.items.map((item) => (
              <li key={item.product_id}>
                <div>
                  <strong>{item.product_name}</strong>
                  <span>{item.quantity} × {formatClp(item.unit_price)}</span>
                </div>
                <strong>{formatClp(item.quantity * item.unit_price)}</strong>
              </li>
            ))}
          </ul>
          <dl className="receipt-totals">
            <div><dt>Neto</dt><dd>{formatClp(detail.net_amount)}</dd></div>
            <div><dt>Impuesto (15%)</dt><dd>{formatClp(detail.tax_amount)}</dd></div>
            <div className="receipt-totals__total">
              <dt>Total</dt><dd>{formatClp(detail.total_amount)}</dd>
            </div>
          </dl>
          <button className="secondary-action print-action" type="button" onClick={() => window.print()}>
            Imprimir boleta
          </button>
        </article>
      )}
    </section>
  );
}
