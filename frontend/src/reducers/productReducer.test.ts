import { configureStore } from "@reduxjs/toolkit";
import { afterEach, describe, expect, it, vi } from "vitest";

import { productService } from "../services/productService";
import cartReducer from "./cartReducer";
import healthReducer from "./healthReducer";
import productReducer, { loadProducts } from "./productReducer";
import receiptReducer from "./receiptReducer";

describe("loadProducts", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("loads the catalog only once while a request is in progress", async () => {
    const getProducts = vi
      .spyOn(productService, "getProducts")
      .mockResolvedValue([{ id: 1, name: "leche", price: 1000 }]);
    const testStore = configureStore({
      reducer: {
        cart: cartReducer,
        health: healthReducer,
        products: productReducer,
        receipts: receiptReducer,
      },
    });

    const firstLoad = testStore.dispatch(loadProducts());
    const duplicateLoad = testStore.dispatch(loadProducts());
    await Promise.all([firstLoad, duplicateLoad]);

    expect(getProducts).toHaveBeenCalledOnce();
    expect(testStore.getState().products).toEqual({
      data: [{ id: 1, name: "leche", price: 1000 }],
      error: null,
      requestStatus: "ready",
    });
  });
});
