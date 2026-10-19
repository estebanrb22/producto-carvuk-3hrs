import { configureStore } from "@reduxjs/toolkit";
import { afterEach, describe, expect, it, vi } from "vitest";

import cartReducer, { addProduct, createReceipt } from "../reducers/cartReducer";
import healthReducer from "../reducers/healthReducer";
import productReducer from "../reducers/productReducer";
import receiptReducer from "../reducers/receiptReducer";
import type { Receipt } from "../types/catalog";
import { receiptService } from "./receiptService";

const getToken = async () => "test-session-token";
const receipt: Receipt = {
  id: 4,
  net_amount: 2000,
  tax_rate: "0.1500",
  tax_amount: 300,
  total_amount: 2300,
  created_at: "2026-10-19T16:00:00Z",
  issuance: { status: "pending", sii_code: null, pdf_url: null },
  items: [
    {
      product_id: 1,
      product_name: "Aceite vegetal",
      quantity: 1,
      unit_price: 2000,
    },
  ],
};

describe("receiptService", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("creates an owned receipt without sending a user ID or price", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => receipt,
    });
    vi.stubGlobal("fetch", fetchMock);
    const testStore = configureStore({
      reducer: {
        cart: cartReducer,
        health: healthReducer,
        products: productReducer,
        receipts: receiptReducer,
      },
    });

    testStore.dispatch(addProduct({ id: 1, name: "Aceite vegetal", price: 2000 }));
    await testStore.dispatch(createReceipt(getToken, "user_test"));

    const [path, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(path).toBe("/api/receipts");
    expect(new Headers(init.headers).get("Authorization")).toBe(
      "Bearer test-session-token",
    );
    expect(init.body).toBe(
      JSON.stringify({ items: [{ product_id: 1, quantity: 1 }] }),
    );
    expect(testStore.getState().cart.createdReceipt).toEqual(receipt);
    expect(testStore.getState().cart.products).toEqual([]);
  });

  it("reports an unsuccessful receipt request", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        status: 500,
        json: async () => ({}),
      }),
    );

    await expect(
      receiptService.createReceipt(
        [
          {
            product: { id: 1, name: "Aceite vegetal", price: 2000 },
            quantity: 1,
          },
        ],
        getToken,
      ),
    ).rejects.toThrow("No se pudo crear la boleta");
  });

  it("loads the current user's history and an individual receipt", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => [receipt],
    });
    vi.stubGlobal("fetch", fetchMock);

    await expect(receiptService.getReceipts(getToken)).resolves.toEqual([receipt]);
    expect(fetchMock.mock.calls[0][0]).toBe("/api/receipts");

    fetchMock.mockResolvedValueOnce({ ok: true, json: async () => receipt });
    await expect(receiptService.getReceipt(4, getToken)).resolves.toEqual(receipt);
    expect(fetchMock.mock.calls[1][0]).toBe("/api/receipts/4");
  });
});
