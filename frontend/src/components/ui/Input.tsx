import { forwardRef, useId, type InputHTMLAttributes } from "react";

import { cn } from "@/lib/cn";

interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  helperText?: string;
  error?: string;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ label, helperText, error, id, className, ...props }, ref) => {
    const generatedId = useId();
    const inputId = id ?? generatedId;
    const describedById = `${inputId}-description`;
    const hasError = Boolean(error);

    return (
      <div className="flex flex-col gap-1">
        {label ? (
          <label
            htmlFor={inputId}
            className="text-sm font-medium text-gray-700"
          >
            {label}
          </label>
        ) : null}
        <input
          ref={ref}
          id={inputId}
          aria-invalid={hasError || undefined}
          aria-describedby={helperText || error ? describedById : undefined}
          className={cn(
            "h-10 w-full rounded-md border bg-white px-3 text-sm text-gray-900 shadow-sm",
            "placeholder:text-gray-400 focus:outline-none focus:ring-2 focus:ring-offset-0",
            hasError
              ? "border-red-400 focus:ring-red-500"
              : "border-gray-300 focus:ring-brand-600",
            "disabled:cursor-not-allowed disabled:bg-gray-50",
            className,
          )}
          {...props}
        />
        {error ? (
          <p id={describedById} className="text-sm text-red-600">
            {error}
          </p>
        ) : helperText ? (
          <p id={describedById} className="text-sm text-gray-500">
            {helperText}
          </p>
        ) : null}
      </div>
    );
  },
);

Input.displayName = "Input";
