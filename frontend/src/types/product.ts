export interface Product {
  id: number;
  name: string;
  sku: string;
  price: string;
  quantity_in_stock: number;
  created_at: string;
}

export interface ProductCreateInput {
  name: string;
  sku: string;
  price: string;
  quantity_in_stock: number;
}

export type ProductUpdateInput = ProductCreateInput;
