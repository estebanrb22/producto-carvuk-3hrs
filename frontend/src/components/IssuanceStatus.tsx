import type { ReceiptIssuance } from "../types/catalog";

interface IssuanceStatusProps {
  issuance: ReceiptIssuance;
  showDocument?: boolean;
}

const labels = {
  pending: "Emisión en proceso",
  failed: "Emisión no enviada",
  issued: "Emitida por SII",
};

export default function IssuanceStatus({
  issuance,
  showDocument = false,
}: IssuanceStatusProps) {
  return (
    <div className="issuance-block">
      <span className={`issuance-badge issuance-badge--${issuance.status}`}>
        {labels[issuance.status]}
      </span>
      {issuance.status === "pending" && showDocument && (
        <p>La compra está registrada. El documento aparecerá al recibir el callback.</p>
      )}
      {issuance.status === "failed" && showDocument && (
        <p>No fue posible enviar la solicitud de emisión.</p>
      )}
      {issuance.status === "issued" && (
        <div className="issuance-document">
          <span>Número SII: <strong>{issuance.sii_code}</strong></span>
          {issuance.pdf_url && (
            <a
              href={issuance.pdf_url}
              target="_blank"
              rel="noopener noreferrer"
              referrerPolicy="no-referrer"
            >
              Abrir PDF
            </a>
          )}
        </div>
      )}
    </div>
  );
}
