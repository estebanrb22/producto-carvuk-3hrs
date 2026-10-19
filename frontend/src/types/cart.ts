import type { Product } from "./catalog";

export interface CartProduct {
  product: Product;
  quantity: number;
}

export interface Cart {
  products: CartProduct[];
  actual_price: number;
}
