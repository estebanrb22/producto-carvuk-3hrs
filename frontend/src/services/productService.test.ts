import { afterEach, describe, expect, it, vi } from "vitest";

import { productService } from "./productService";

describe("productService", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("loads API products", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => [
        { id: 1, name: "aceite", price: 2000 },
        { id: 2, name: "pan", price: 500 },
      ],
    });
    vi.stubGlobal("fetch", fetchMock);

    await expect(productService.getProducts()).resolves.toEqual([
      { id: 1, name: "aceite", price: 2000 },
      { id: 2, name: "pan", price: 500 },
    ]);
    expect(fetchMock).toHaveBeenCalledOnce();
    expect(fetchMock).toHaveBeenCalledWith("/api/products", {
      signal: undefined,
    });
  });

  it("reports an unsuccessful catalog request", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({ ok: false }));

    await expect(productService.getProducts()).rejects.toThrow(
      "No se pudieron cargar los productos",
    );
  });
});
