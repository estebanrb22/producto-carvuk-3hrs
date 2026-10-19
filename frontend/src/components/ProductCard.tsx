import type { Product } from "../types/catalog";

interface ProductCardProps {
  disabled?: boolean;
  product: Product;
  onAdd: () => void;
}

export default function ProductCard({ disabled, product, onAdd }: ProductCardProps) {
  return (
    <article className="product-card">
      <div>
        <p className="card-label">Producto</p>
        <h2>{product.name}</h2>
      </div>
      <p className="card-price">{product.price.toLocaleString("es-CL")} CLP</p>
      <button
        aria-label={`Agregar ${product.name} al carrito`}
        className="card-action"
        disabled={disabled}
        type="button"
        onClick={onAdd}
      >
        Agregar al carrito
      </button>
    </article>
  );
}
