import { describe, expect, it } from "vitest";

import type { Product } from "../types/catalog";
import cartReducer, {
  addProduct,
  checkoutReceived,
  checkoutRequested,
  removeProduct,
  resetCart,
} from "./cartReducer";

const milk: Product = { id: 1, name: "leche", price: 1000 };
const bread: Product = { id: 2, name: "pan", price: 500 };

const checkoutState = {
  checkoutError: null,
  checkoutOwnerId: null,
  checkoutStatus: "idle",
  createdReceipt: null,
};

describe("cartReducer", () => {
  it("adds products and increments the quantity of an existing product", () => {
    let state = cartReducer(undefined, addProduct(milk));
    state = cartReducer(state, addProduct(bread));
    state = cartReducer(state, addProduct(milk));

    expect(state).toEqual({
      products: [
        { product: milk, quantity: 2 },
        { product: bread, quantity: 1 },
      ],
      actual_price: 2500,
      ...checkoutState,
    });
  });

  it("decrements quantities and removes products when they reach zero", () => {
    let state = cartReducer(undefined, addProduct(milk));
    state = cartReducer(state, addProduct(milk));
    state = cartReducer(state, removeProduct(milk));

    expect(state).toEqual({
      products: [{ product: milk, quantity: 1 }],
      actual_price: 1000,
      ...checkoutState,
    });

    state = cartReducer(state, removeProduct(milk));

    expect(state).toEqual({ products: [], actual_price: 0, ...checkoutState });
  });

  it("does not change the cart when removing a missing product", () => {
    const state = cartReducer(undefined, removeProduct(bread));

    expect(state).toEqual({ products: [], actual_price: 0, ...checkoutState });
  });

  it("caps each product at the backend quantity limit", () => {
    let state = cartReducer(undefined, addProduct(milk));
    for (let quantity = 1; quantity < 101; quantity += 1) {
      state = cartReducer(state, addProduct(milk));
    }

    expect(state.products).toEqual([{ product: milk, quantity: 99 }]);
    expect(state.actual_price).toBe(99000);
  });

  it("ignores a checkout result after the owning session was reset", () => {
    let state = cartReducer(undefined, addProduct(milk));
    state = cartReducer(state, checkoutRequested("user_a"));
    state = cartReducer(state, resetCart());
    state = cartReducer(state, addProduct(bread));
    state = cartReducer(
      state,
      checkoutReceived({
        ownerId: "user_a",
        receipt: {
          id: 7,
          net_amount: 1000,
          tax_rate: "0.1500",
          tax_amount: 150,
          total_amount: 1150,
          created_at: "2026-10-19T16:00:00Z",
          issuance: { status: "pending", sii_code: null, pdf_url: null },
          items: [],
        },
      }),
    );

    expect(state.products).toEqual([{ product: bread, quantity: 1 }]);
    expect(state.createdReceipt).toBeNull();
  });
});
