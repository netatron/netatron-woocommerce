export interface Product {
  id?: string;
  sku?: string;
  name: string;
  slug?: string;
  description?: string;
  short_description?: string;
  price?: number;
  sale_price?: number;
  stock_status?: string;
  stock_quantity?: number;
  manage_stock?: boolean;
  categories: string[];
  category_ids?: number[];
  tags: string[];
  images: ProductImage[];
  status: string;
  featured: boolean;
  created_at?: string;
  updated_at?: string;
}

export interface ProductImage {
  url: string;
  alt_text?: string;
  position?: number;
}
