import { RouterProvider } from "react-router-dom";

import { router } from "@/app/routes";
import { QueryProvider } from "@/app/providers/QueryProvider";
import { ToastProvider } from "@/app/providers/ToastProvider";

export function AppProviders() {
  return (
    <QueryProvider>
      <ToastProvider>
        <RouterProvider router={router} />
      </ToastProvider>
    </QueryProvider>
  );
}
