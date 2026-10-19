export interface Product {
  id: number;
  name: string;
  price: number;
}

export interface ReceiptItem {
  product_id: number;
  product_name: string;
  quantity: number;
  unit_price: number;
}

export type IssuanceStatus = "pending" | "failed" | "issued";

export interface ReceiptIssuance {
  status: IssuanceStatus;
  sii_code: string | null;
  pdf_url: string | null;
}

export interface Receipt {
  id: number;
  net_amount: number;
  tax_rate: string;
  tax_amount: number;
  total_amount: number;
  created_at: string;
  items: ReceiptItem[];
  issuance: ReceiptIssuance;
}

export type Catalog = Product[];
