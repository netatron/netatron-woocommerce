export interface ActionResponse {
  success: boolean;
  action: string;
  request_id?: string;
  products?: Product[];
  pagination?: Pagination;
  product?: Product;
  product_id?: string;
  deleted?: boolean;
  error?: {
    code: string;
    message: string;
    details?: unknown;
  };
  executed_at?: string;
  execution_time_ms?: number;
}

export interface Pagination {
  total: number;
  per_page: number;
  page: number;
  total_pages: number;
}
