import { createSlice, type PayloadAction } from "@reduxjs/toolkit";

import { productService } from "../services/productService";
import type { AppDispatch, RootState } from "../store";
import type { Catalog } from "../types/catalog";

type RequestStatus = "idle" | "loading" | "ready" | "failed";

interface ProductState {
  data: Catalog;
  error: string | null;
  requestStatus: RequestStatus;
}

const initialState: ProductState = {
  data: [],
  error: null,
  requestStatus: "idle",
};

const productSlice = createSlice({
  name: "products",
  initialState,
  reducers: {
    productsRequested(state) {
      state.error = null;
      state.requestStatus = "loading";
    },
    productsReceived(state, action: PayloadAction<Catalog>) {
      state.data = action.payload;
      state.error = null;
      state.requestStatus = "ready";
    },
    productsFailed(state, action: PayloadAction<string>) {
      state.data = [];
      state.error = action.payload;
      state.requestStatus = "failed";
    },
  },
});

export const { productsFailed, productsReceived, productsRequested } =
  productSlice.actions;

export const loadProducts =
  (signal?: AbortSignal) =>
  async (dispatch: AppDispatch, getState: () => RootState): Promise<void> => {
    const { requestStatus } = getState().products;
    if (requestStatus === "loading" || requestStatus === "ready") {
      return;
    }

    dispatch(productsRequested());

    try {
      dispatch(productsReceived(await productService.getProducts(signal)));
    } catch (error: unknown) {
      if (signal?.aborted) {
        return;
      }
      const message =
        error instanceof Error
          ? error.message
          : "No se pudieron cargar los productos";
      dispatch(productsFailed(message));
    }
  };

export default productSlice.reducer;
