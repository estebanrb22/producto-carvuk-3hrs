import type { TokenProvider } from "./apiClient";
import { authenticatedRequest } from "./apiClient";
import type { CartProduct } from "../types/cart";
import type { Receipt } from "../types/catalog";

async function getReceipts(
  getToken: TokenProvider,
  signal?: AbortSignal,
): Promise<Receipt[]> {
  return authenticatedRequest<Receipt[]>(
    "/api/receipts",
    getToken,
    { signal },
    "No se pudieron cargar las boletas",
  );
}

async function getReceipt(
  receiptId: number,
  getToken: TokenProvider,
  signal?: AbortSignal,
): Promise<Receipt> {
  return authenticatedRequest<Receipt>(
    `/api/receipts/${receiptId}`,
    getToken,
    { signal },
    "No se pudo cargar la boleta",
  );
}

async function createReceipt(
  products: CartProduct[],
  getToken: TokenProvider,
): Promise<Receipt> {
  return authenticatedRequest<Receipt>(
    "/api/receipts",
    getToken,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        items: products.map(({ product, quantity }) => ({
          product_id: product.id,
          quantity,
        })),
      }),
    },
    "No se pudo crear la boleta",
  );
}

export const receiptService = {
  createReceipt,
  getReceipt,
  getReceipts,
};
