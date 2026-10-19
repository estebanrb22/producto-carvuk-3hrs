import { createSlice, type PayloadAction } from "@reduxjs/toolkit";

import type { TokenProvider } from "../services/apiClient";
import { receiptService } from "../services/receiptService";
import type { AppDispatch } from "../store";
import type { Receipt } from "../types/catalog";

type RequestStatus = "idle" | "loading" | "ready" | "failed";

interface ReceiptState {
  detail: Receipt | null;
  detailError: string | null;
  detailReceiptId: number | null;
  detailRefreshing: boolean;
  detailRequestId: number | null;
  detailStatus: RequestStatus;
  history: Receipt[];
  historyError: string | null;
  historyRefreshing: boolean;
  historyRequestId: number | null;
  historyStatus: RequestStatus;
}

const initialState: ReceiptState = {
  detail: null,
  detailError: null,
  detailReceiptId: null,
  detailRefreshing: false,
  detailRequestId: null,
  detailStatus: "idle",
  history: [],
  historyError: null,
  historyRefreshing: false,
  historyRequestId: null,
  historyStatus: "idle",
};

let nextRequestId = 0;

const receiptSlice = createSlice({
  name: "receipts",
  initialState,
  reducers: {
    resetReceipts() {
      return initialState;
    },
    historyRequested(
      state,
      action: PayloadAction<{ requestId: number; background: boolean }>,
    ) {
      state.historyError = null;
      state.historyRequestId = action.payload.requestId;
      state.historyRefreshing = action.payload.background;
      if (!action.payload.background) state.historyStatus = "loading";
    },
    historyReceived(
      state,
      action: PayloadAction<{ requestId: number; receipts: Receipt[] }>,
    ) {
      if (state.historyRequestId !== action.payload.requestId) return;
      state.history = action.payload.receipts;
      state.historyRefreshing = false;
      state.historyStatus = "ready";
    },
    historyFailed(
      state,
      action: PayloadAction<{ requestId: number; message: string }>,
    ) {
      if (state.historyRequestId !== action.payload.requestId) return;
      state.historyError = action.payload.message;
      state.historyRefreshing = false;
      if (state.history.length === 0) state.historyStatus = "failed";
    },
    detailRequested(
      state,
      action: PayloadAction<{
        requestId: number;
        receiptId: number;
        background: boolean;
      }>,
    ) {
      state.detailError = null;
      state.detailReceiptId = action.payload.receiptId;
      state.detailRequestId = action.payload.requestId;
      state.detailRefreshing = action.payload.background;
      if (!action.payload.background) {
        state.detail = null;
        state.detailStatus = "loading";
      }
    },
    detailReceived(
      state,
      action: PayloadAction<{ requestId: number; receipt: Receipt }>,
    ) {
      if (state.detailRequestId !== action.payload.requestId) return;
      state.detail = action.payload.receipt;
      state.detailRefreshing = false;
      state.detailStatus = "ready";
    },
    detailFailed(
      state,
      action: PayloadAction<{ requestId: number; message: string }>,
    ) {
      if (state.detailRequestId !== action.payload.requestId) return;
      state.detailError = action.payload.message;
      state.detailRefreshing = false;
      if (state.detail === null) state.detailStatus = "failed";
    },
  },
});

export const { resetReceipts } = receiptSlice.actions;
const {
  detailFailed,
  detailReceived,
  detailRequested,
  historyFailed,
  historyReceived,
  historyRequested,
} = receiptSlice.actions;

export const loadReceipts =
  (
    getToken: TokenProvider,
    signal?: AbortSignal,
    background = false,
  ) =>
  async (dispatch: AppDispatch): Promise<void> => {
    const requestId = ++nextRequestId;
    dispatch(historyRequested({ requestId, background }));
    try {
      const receipts = await receiptService.getReceipts(getToken, signal);
      if (!signal?.aborted) dispatch(historyReceived({ requestId, receipts }));
    } catch (error: unknown) {
      if (!signal?.aborted) {
        dispatch(
          historyFailed({
            requestId,
            message:
              error instanceof Error
                ? error.message
                : "No se pudieron cargar las boletas",
          }),
        );
      }
    }
  };

export const loadReceipt =
  (
    receiptId: number,
    getToken: TokenProvider,
    signal?: AbortSignal,
    background = false,
  ) =>
  async (dispatch: AppDispatch): Promise<void> => {
    const requestId = ++nextRequestId;
    dispatch(detailRequested({ requestId, receiptId, background }));
    try {
      const receipt = await receiptService.getReceipt(
        receiptId,
        getToken,
        signal,
      );
      if (!signal?.aborted) dispatch(detailReceived({ requestId, receipt }));
    } catch (error: unknown) {
      if (!signal?.aborted) {
        dispatch(
          detailFailed({
            requestId,
            message:
              error instanceof Error
                ? error.message
                : "No se pudo cargar la boleta",
          }),
        );
      }
    }
  };

export default receiptSlice.reducer;
