import { configureStore } from "@reduxjs/toolkit";
import { afterEach, describe, expect, it, vi } from "vitest";

import { receiptService } from "../services/receiptService";
import cartReducer from "./cartReducer";
import healthReducer from "./healthReducer";
import productReducer from "./productReducer";
import receiptReducer, { loadReceipt } from "./receiptReducer";

const receipt = {
  id: 7,
  net_amount: 1000,
  tax_rate: "0.1500",
  tax_amount: 150,
  total_amount: 1150,
  created_at: "2026-10-19T16:00:00Z",
  issuance: { status: "pending" as const, sii_code: null, pdf_url: null },
  items: [],
};

function createTestStore() {
  return configureStore({
    reducer: {
      cart: cartReducer,
      health: healthReducer,
      products: productReducer,
      receipts: receiptReducer,
    },
  });
}

describe("loadReceipt", () => {
  afterEach(() => vi.restoreAllMocks());

  it("preserves receipt content when a background refresh fails", async () => {
    const getReceipt = vi
      .spyOn(receiptService, "getReceipt")
      .mockResolvedValueOnce(receipt)
      .mockRejectedValueOnce(new Error("Sin conexión"));
    const testStore = createTestStore();
    const getToken = vi.fn(async () => "token");

    await testStore.dispatch(loadReceipt(7, getToken));
    await testStore.dispatch(loadReceipt(7, getToken, undefined, true));

    expect(getReceipt).toHaveBeenCalledTimes(2);
    expect(testStore.getState().receipts).toMatchObject({
      detail: receipt,
      detailError: "Sin conexión",
      detailRefreshing: false,
      detailStatus: "ready",
    });
  });
});
