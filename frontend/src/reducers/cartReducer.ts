import { createSlice, type PayloadAction } from "@reduxjs/toolkit";

import { MAX_ITEM_QUANTITY } from "../constants";
import type { TokenProvider } from "../services/apiClient";
import { receiptService } from "../services/receiptService";
import type { AppDispatch, RootState } from "../store";
import type { Cart } from "../types/cart";
import type { Product, Receipt } from "../types/catalog";

type CheckoutStatus = "idle" | "loading" | "ready" | "failed";

interface CartState extends Cart {
  checkoutError: string | null;
  checkoutOwnerId: string | null;
  checkoutStatus: CheckoutStatus;
  createdReceipt: Receipt | null;
}

const initialState: CartState = {
  products: [],
  actual_price: 0,
  checkoutError: null,
  checkoutOwnerId: null,
  checkoutStatus: "idle",
  createdReceipt: null,
};

function calculateActualPrice(products: Cart["products"]): number {
  return products.reduce(
    (total, { product, quantity }) => total + product.price * quantity,
    0,
  );
}

const cartSlice = createSlice({
  name: "cart",
  initialState,
  reducers: {
    addProduct(state, action: PayloadAction<Product>) {
      if (state.checkoutStatus === "loading") return;
      const item = state.products.find(
        ({ product }) => product.id === action.payload.id,
      );
      if (item) {
        if (item.quantity < MAX_ITEM_QUANTITY) item.quantity += 1;
      } else {
        state.products.push({ product: action.payload, quantity: 1 });
      }
      state.actual_price = calculateActualPrice(state.products);
      state.checkoutError = null;
      state.createdReceipt = null;
    },
    removeProduct(state, action: PayloadAction<Product>) {
      if (state.checkoutStatus === "loading") return;
      const itemIndex = state.products.findIndex(
        ({ product }) => product.id === action.payload.id,
      );
      if (itemIndex === -1) return;
      const item = state.products[itemIndex];
      if (item.quantity === 1) state.products.splice(itemIndex, 1);
      else item.quantity -= 1;
      state.actual_price = calculateActualPrice(state.products);
      state.checkoutError = null;
    },
    clearCart(state) {
      if (state.checkoutStatus === "loading") return;
      state.products = [];
      state.actual_price = 0;
      state.checkoutError = null;
      state.createdReceipt = null;
    },
    resetCart() {
      return initialState;
    },
    checkoutRequested(state, action: PayloadAction<string>) {
      state.checkoutError = null;
      state.checkoutOwnerId = action.payload;
      state.checkoutStatus = "loading";
      state.createdReceipt = null;
    },
    checkoutReceived(
      state,
      action: PayloadAction<{ ownerId: string; receipt: Receipt }>,
    ) {
      if (state.checkoutOwnerId !== action.payload.ownerId) return;
      state.actual_price = 0;
      state.checkoutOwnerId = null;
      state.checkoutStatus = "ready";
      state.createdReceipt = action.payload.receipt;
      state.products = [];
    },
    checkoutFailed(
      state,
      action: PayloadAction<{ message: string; ownerId: string }>,
    ) {
      if (state.checkoutOwnerId !== action.payload.ownerId) return;
      state.checkoutError = action.payload.message;
      state.checkoutOwnerId = null;
      state.checkoutStatus = "failed";
    },
  },
});

export const {
  addProduct,
  checkoutFailed,
  checkoutReceived,
  checkoutRequested,
  clearCart,
  removeProduct,
  resetCart,
} = cartSlice.actions;

export const createReceipt =
  (getToken: TokenProvider, ownerId: string) =>
  async (dispatch: AppDispatch, getState: () => RootState): Promise<void> => {
    const cart = getState().cart;
    if (cart.products.length === 0 || cart.checkoutStatus === "loading") return;

    const submittedProducts = cart.products.map((item) => ({
      product: item.product,
      quantity: item.quantity,
    }));
    dispatch(checkoutRequested(ownerId));
    try {
      dispatch(
        checkoutReceived({
          ownerId,
          receipt: await receiptService.createReceipt(submittedProducts, getToken),
        }),
      );
    } catch (error: unknown) {
      dispatch(
        checkoutFailed({
          message:
            error instanceof Error ? error.message : "No se pudo crear la boleta",
          ownerId,
        }),
      );
    }
  };

export default cartSlice.reducer;
