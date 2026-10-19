import { configureStore } from "@reduxjs/toolkit";
import { fireEvent, render, screen } from "@testing-library/react";
import { Provider } from "react-redux";
import { afterEach, describe, expect, it, vi } from "vitest";

import App from "./App";
import cartReducer from "./reducers/cartReducer";
import healthReducer from "./reducers/healthReducer";
import productReducer from "./reducers/productReducer";
import receiptReducer from "./reducers/receiptReducer";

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

const receipt = {
  id: 7,
  net_amount: 2500,
  tax_rate: "0.1500",
  tax_amount: 375,
  total_amount: 2875,
  created_at: "2026-10-19T16:00:00Z",
  issuance: { status: "pending", sii_code: null, pdf_url: null },
  items: [
    {
      product_id: 1,
      product_name: "Aceite vegetal",
      quantity: 1,
      unit_price: 1500,
    },
    {
      product_id: 2,
      product_name: "Pan de molde",
      quantity: 2,
      unit_price: 500,
    },
  ],
};

describe("App", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("loads the public catalog and adds a product to the cart", async () => {
    window.history.pushState({}, "", "/");
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => [{ id: 1, name: "Leche entera", price: 1000 }],
    });
    vi.stubGlobal("fetch", fetchMock);
    const testStore = createTestStore();

    render(<Provider store={testStore}><App /></Provider>);

    expect(
      screen.getByRole("heading", { name: /Tu compra cotidiana/i }),
    ).toBeInTheDocument();
    expect(await screen.findByRole("heading", { name: "Leche entera" })).toBeInTheDocument();
    fireEvent.click(
      screen.getByRole("button", { name: "Agregar Leche entera al carrito" }),
    );

    expect(testStore.getState().cart.products).toEqual([
      {
        product: { id: 1, name: "Leche entera", price: 1000 },
        quantity: 1,
      },
    ]);
    expect(fetchMock).toHaveBeenCalledOnce();
  });

  it("renders the authenticated user's receipt history", async () => {
    window.history.pushState({}, "", "/receipts");
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({ ok: true, json: async () => [receipt] }),
    );

    render(<Provider store={createTestStore()}><App /></Provider>);

    expect(
      screen.getByRole("heading", { name: /Tus boletas/i }),
    ).toBeInTheDocument();
    expect(await screen.findByText(/2\.875/)).toBeInTheDocument();
    expect(screen.getByText("Aceite vegetal")).toBeInTheDocument();
    expect(screen.getByText("Emisión en proceso")).toBeInTheDocument();
  });

  it("loads an owned receipt from its route", async () => {
    window.history.pushState({}, "", "/receipts/7");
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => receipt,
    });
    vi.stubGlobal("fetch", fetchMock);

    render(<Provider store={createTestStore()}><App /></Provider>);

    expect(await screen.findByRole("heading", { name: "Boleta #7" })).toBeInTheDocument();
    expect(screen.getByText("Impuesto (15%)")).toBeInTheDocument();
    expect(fetchMock.mock.calls[0][0]).toBe("/api/receipts/7");
  });

  it("loads readiness from the status view", async () => {
    window.history.pushState({}, "", "/status");
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({ status: "ok", database: "connected" }),
      }),
    );

    render(<Provider store={createTestStore()}><App /></Provider>);
    expect(await screen.findByText("System ready: database connected")).toBeInTheDocument();
  });
});
