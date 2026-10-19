import type { Product } from "../types/catalog";

async function getProducts(signal?: AbortSignal): Promise<Product[]> {
  const response = await fetch("/api/products", { signal });

  if (!response.ok) {
    throw new Error("No se pudieron cargar los productos");
  }

  return response.json() as Promise<Product[]>;
}

export const productService = {
  getProducts,
};
