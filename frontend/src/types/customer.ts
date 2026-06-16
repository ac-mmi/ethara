export interface Customer {
  id: number;
  full_name: string;
  email: string;
  phone: string | null;
  created_at: string;
}

export interface CustomerCreateInput {
  full_name: string;
  email: string;
  phone?: string | null;
}
