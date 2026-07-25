import { configureStore } from "@reduxjs/toolkit";
import { complaintsApi } from "../api/complaintsApi";
import uiReducer from "../features/ui/uiSlice";

export const store = configureStore({
  reducer: {
    ui: uiReducer,
    [complaintsApi.reducerPath]: complaintsApi.reducer,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware().concat(complaintsApi.middleware),
});
