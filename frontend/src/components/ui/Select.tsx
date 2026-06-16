import {
  forwardRef,
  useId,
  type SelectHTMLAttributes,
  type ReactNode,
} from "react";

import { cn } from "@/lib/cn";

interface SelectProps extends SelectHTMLAttributes<HTMLSelectElement> {
  label?: string;
  helperText?: string;
  error?: string;
  children: ReactNode;
}

export const Select = forwardRef<HTMLSelectElement, SelectProps>(
  ({ label, helperText, error, id, className, children, ...props }, ref) => {
    const generatedId = useId();
    const selectId = id ?? generatedId;
    const describedById = `${selectId}-description`;
    const hasError = Boolean(error);

    return (
      <div className="flex flex-col gap-1">
        {label ? (
          <label
            htmlFor={selectId}
            className="text-sm font-medium text-gray-700"
          >
            {label}
          </label>
        ) : null}
        <select
          ref={ref}
          id={selectId}
          aria-invalid={hasError || undefined}
          aria-describedby={helperText || error ? describedById : undefined}
          className={cn(
            "h-10 w-full rounded-md border bg-white px-3 text-sm text-gray-900 shadow-sm",
            "focus:outline-none focus:ring-2",
            hasError
              ? "border-red-400 focus:ring-red-500"
              : "border-gray-300 focus:ring-brand-600",
            "disabled:cursor-not-allowed disabled:bg-gray-50",
            className,
          )}
          {...props}
        >
          {children}
        </select>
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

Select.displayName = "Select";
