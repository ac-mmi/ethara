import { formatCurrency } from "@/lib/format";

interface CurrencyProps {
  value: string | number;
  className?: string;
}

export function Currency({ value, className }: CurrencyProps) {
  return <span className={className}>{formatCurrency(value)}</span>;
}
