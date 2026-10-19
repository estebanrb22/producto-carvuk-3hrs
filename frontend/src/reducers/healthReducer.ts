import { createSlice, type PayloadAction } from "@reduxjs/toolkit";

import { healthService } from "../services/healthService";
import type { AppDispatch } from "../store";
import type { HealthStatus } from "../types/health";

type RequestStatus = "idle" | "loading" | "ready" | "failed";

interface HealthState {
  data: HealthStatus | null;
  error: string | null;
  requestStatus: RequestStatus;
}

const initialState: HealthState = {
  data: null,
  error: null,
  requestStatus: "idle",
};

const healthSlice = createSlice({
  name: "health",
  initialState,
  reducers: {
    readinessRequested(state) {
      state.error = null;
      state.requestStatus = "loading";
    },
    readinessReceived(state, action: PayloadAction<HealthStatus>) {
      state.data = action.payload;
      state.error = null;
      state.requestStatus = "ready";
    },
    readinessFailed(state, action: PayloadAction<string>) {
      state.data = null;
      state.error = action.payload;
      state.requestStatus = "failed";
    },
  },
});

export const { readinessFailed, readinessReceived, readinessRequested } =
  healthSlice.actions;

export const loadReadiness =
  (signal?: AbortSignal) => async (dispatch: AppDispatch): Promise<void> => {
    dispatch(readinessRequested());

    try {
      const health = await healthService.getReadiness(signal);
      dispatch(readinessReceived(health));
    } catch (error: unknown) {
      if (signal?.aborted) {
        return;
      }

      const message =
        error instanceof Error ? error.message : "The services are unavailable";
      dispatch(readinessFailed(message));
    }
  };

export default healthSlice.reducer;
