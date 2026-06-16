import { useEffect, type ReactNode } from "react";

import { cn } from "@/lib/cn";

type DrawerSide = "left" | "right";

interface DrawerProps {
  open: boolean;
  onClose: () => void;
  title?: ReactNode;
  children: ReactNode;
  footer?: ReactNode;
  side?: DrawerSide;
  dismissible?: boolean;
}

export function Drawer({
  open,
  onClose,
  title,
  children,
  footer,
  side = "right",
  dismissible = true,
}: DrawerProps) {
  useEffect(() => {
    if (!open) {
      return;
    }

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape" && dismissible) {
        onClose();
      }
    };

    document.addEventListener("keydown", handleKeyDown);
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";

    return () => {
      document.removeEventListener("keydown", handleKeyDown);
      document.body.style.overflow = previousOverflow;
    };
  }, [open, dismissible, onClose]);

  if (!open) {
    return null;
  }

  return (
    <div className="fixed inset-0 z-50" role="dialog" aria-modal="true">
      <div
        className="absolute inset-0 bg-black/40"
        aria-hidden="true"
        onClick={dismissible ? onClose : undefined}
      />
      <aside
        className={cn(
          "absolute top-0 flex h-full w-full max-w-md flex-col bg-white shadow-xl",
          side === "right" ? "right-0" : "left-0",
        )}
      >
        {title ? (
          <div className="flex items-center justify-between border-b border-gray-100 px-4 py-3">
            <h2 className="text-base font-semibold text-gray-900">{title}</h2>
            <button
              type="button"
              onClick={onClose}
              aria-label="Close panel"
              className="rounded-md p-1 text-gray-400 hover:bg-gray-100 hover:text-gray-600"
            >
              <span aria-hidden="true" className="text-lg leading-none">
                &times;
              </span>
            </button>
          </div>
        ) : null}

        <div className="flex-1 overflow-y-auto px-4 py-4">{children}</div>

        {footer ? (
          <div className="flex justify-end gap-2 border-t border-gray-100 px-4 py-3">
            {footer}
          </div>
        ) : null}
      </aside>
    </div>
  );
}
