import { configureStore } from "@reduxjs/toolkit";

import cartReducer from "./reducers/cartReducer";
import healthReducer from "./reducers/healthReducer";
import productReducer from "./reducers/productReducer";
import receiptReducer from "./reducers/receiptReducer";

export const store = configureStore({
  reducer: {
    cart: cartReducer,
    health: healthReducer,
    products: productReducer,
    receipts: receiptReducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
