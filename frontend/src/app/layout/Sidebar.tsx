import { NavLink } from "react-router-dom";

import { paths } from "@/app/routes/paths";

const navItems = [
  { to: paths.dashboard, label: "Dashboard", end: true },
  { to: paths.products, label: "Products" },
  { to: paths.customers, label: "Customers" },
  { to: paths.orders, label: "Orders" },
];

export function Sidebar() {
  return (
    <nav className="flex flex-col gap-1 p-4">
      {navItems.map((item) => (
        <NavLink
          key={item.to}
          to={item.to}
          end={item.end}
          className={({ isActive }) =>
            [
              "rounded-md px-3 py-2 text-sm font-medium transition-colors",
              isActive
                ? "bg-brand-50 text-brand-700"
                : "text-gray-600 hover:bg-gray-100 hover:text-gray-900",
            ].join(" ")
          }
        >
          {item.label}
        </NavLink>
      ))}
    </nav>
  );
}
