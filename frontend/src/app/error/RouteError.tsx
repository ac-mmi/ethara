import { useRouteError, isRouteErrorResponse } from "react-router-dom";

export function RouteError() {
  const error = useRouteError();

  let message = "An unexpected error occurred.";
  if (isRouteErrorResponse(error)) {
    message = `${error.status} ${error.statusText}`;
  } else if (error instanceof Error) {
    message = error.message;
  }

  return (
    <div className="flex min-h-[60vh] flex-col items-center justify-center gap-2 p-8 text-center">
      <h1 className="text-xl font-semibold text-gray-900">Something broke</h1>
      <p className="text-gray-600">{message}</p>
    </div>
  );
}
