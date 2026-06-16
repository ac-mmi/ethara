import { Sidebar } from "@/app/layout/Sidebar";

interface MobileNavProps {
  open: boolean;
  onClose: () => void;
}

export function MobileNav({ open, onClose }: MobileNavProps) {
  if (!open) {
    return null;
  }

  return (
    <div className="fixed inset-0 z-40 md:hidden">
      <div
        className="absolute inset-0 bg-black/40"
        onClick={onClose}
        aria-hidden="true"
      />
      <aside className="absolute left-0 top-0 h-full w-64 bg-white shadow-xl">
        <div className="flex h-14 items-center border-b border-gray-200 px-4 font-semibold">
          Menu
        </div>
        <div onClick={onClose}>
          <Sidebar />
        </div>
      </aside>
    </div>
  );
}
