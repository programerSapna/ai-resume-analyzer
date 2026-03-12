import { configureStore } from "@reduxjs/toolkit";
// import candidateReducer from "../features/candidates/candidatesSlice";
// import roleReducer from "../features/roles/roleSlice";
import analyzeReducer from "../features/candidate/analyzeSlice";

export const store = configureStore({
  reducer: {
    analyze: analyzeReducer
  }
});

// export const store = configureStore({
//   reducer: {
//     candidate: candidateReducer,
//     roles: roleReducer
//   },
//   devTools: import.meta.env.DEV
// });

// Infer types automatically
export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
