import { Link } from "react-router";

import IssuanceStatus from "./IssuanceStatus";
import type { Receipt } from "../types/catalog";
import { formatClp, formatReceiptDate } from "../utils/format";

interface ReceiptCardProps {
  receipt: Receipt;
}

export default function ReceiptCard({ receipt }: ReceiptCardProps) {
  return (
    <article className="receipt-card">
      <div className="receipt-card__heading">
        <div>
          <p className="card-label">Boleta #{receipt.id}</p>
          <h2>{formatReceiptDate(receipt.created_at)}</h2>
        </div>
        <IssuanceStatus issuance={receipt.issuance} />
      </div>
      <p className="receipt-total">{formatClp(receipt.total_amount)}</p>
      <ul className="receipt-products">
        {receipt.items.map((item) => (
          <li key={item.product_id}>
            <span>{item.product_name}</span>
            <strong>{item.quantity} u.</strong>
          </li>
        ))}
      </ul>
      {receipt.issuance.status === "issued" && (
        <IssuanceStatus issuance={receipt.issuance} showDocument />
      )}
      <Link className="receipt-link" to={`/receipts/${receipt.id}`}>
        Ver detalle de compra
      </Link>
    </article>
  );
}
