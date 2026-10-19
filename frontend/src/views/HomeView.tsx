import { useAuth } from "@clerk/react";
import { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { Link, useNavigate } from "react-router";

import ProductCard from "../components/ProductCard";
import { MAX_ITEM_QUANTITY } from "../constants";
import {
  addProduct,
  clearCart,
  createReceipt,
  removeProduct,
} from "../reducers/cartReducer";
import { loadProducts } from "../reducers/productReducer";
import type { AppDispatch, RootState } from "../store";
import { formatClp } from "../utils/format";

const TAX_RATE = 0.15;

export default function HomeView() {
  const dispatch = useDispatch<AppDispatch>();
  const navigate = useNavigate();
  const { getToken, isLoaded, isSignedIn, userId } = useAuth();
  const { data: products, error, requestStatus } = useSelector(
    (state: RootState) => state.products,
  );
  const cart = useSelector((state: RootState) => state.cart);
  const taxEstimate = Math.round(cart.actual_price * TAX_RATE);
  const checkoutLoading = cart.checkoutStatus === "loading";

  useEffect(() => {
    void dispatch(loadProducts());
  }, [dispatch]);

  function checkout() {
    if (!isLoaded) return;
    if (!isSignedIn || !userId) {
      navigate("/sign-in", { state: { from: "/" } });
      return;
    }
    void dispatch(createReceipt(getToken, userId));
  }

  return (
    <section className="collection-view" aria-labelledby="catalog-title">
      <header className="view-heading hero-heading">
        <p className="eyebrow">Lo esencial, sin vueltas</p>
        <h1 id="catalog-title">Tu compra cotidiana, un poco más feliz.</h1>
        <p className="description">
          Arma tu carrito libremente. Solo te pediremos iniciar sesión al
          finalizar la compra para guardar tu boleta.
        </p>
      </header>

      {(requestStatus === "idle" || requestStatus === "loading") && (
        <p className="view-message" role="status">Preparando el catálogo...</p>
      )}
      {requestStatus === "failed" && (
        <div className="view-message view-message--error" role="alert">
          <p>{error ?? "No fue posible cargar los productos."}</p>
          <button className="text-button" onClick={() => void dispatch(loadProducts())}>
            Reintentar
          </button>
        </div>
      )}
      {requestStatus === "ready" && products.length === 0 && (
        <p className="view-message">No hay productos disponibles.</p>
      )}
      {products.length > 0 && (
        <div className="shop-layout">
          <div className="card-grid product-grid">
            {products.map((product) => (
              <ProductCard
                disabled={
                  checkoutLoading ||
                  cart.products.some(
                    (item) =>
                      item.product.id === product.id &&
                      item.quantity >= MAX_ITEM_QUANTITY,
                  )
                }
                key={product.id}
                product={product}
                onAdd={() => dispatch(addProduct(product))}
              />
            ))}
          </div>
          <aside className="cart-panel" aria-labelledby="cart-title">
            <div className="cart-heading">
              <div>
                <p className="card-label">Tu compra</p>
                <h2 id="cart-title">Carrito</h2>
              </div>
              {cart.products.length > 0 && (
                <button
                  className="text-button"
                  disabled={checkoutLoading}
                  type="button"
                  onClick={() => dispatch(clearCart())}
                >
                  Vaciar
                </button>
              )}
            </div>
            {cart.products.length === 0 ? (
              <p className="cart-empty">Aún no agregas productos.</p>
            ) : (
              <ul className="cart-items" aria-live="polite">
                {cart.products.map(({ product, quantity }) => (
                  <li key={product.id}>
                    <div>
                      <strong>{product.name}</strong>
                      <span>{formatClp(product.price * quantity)}</span>
                    </div>
                    <div className="quantity-actions">
                      <button
                        type="button"
                        disabled={
                          checkoutLoading || quantity >= MAX_ITEM_QUANTITY
                        }
                        aria-label={`Quitar una unidad de ${product.name}`}
                        onClick={() => dispatch(removeProduct(product))}
                      >−</button>
                      <span aria-label={`${quantity} unidades`}>{quantity}</span>
                      <button
                        type="button"
                        disabled={checkoutLoading}
                        aria-label={`Agregar una unidad de ${product.name}`}
                        onClick={() => dispatch(addProduct(product))}
                      >+</button>
                    </div>
                  </li>
                ))}
              </ul>
            )}
            <dl className="cart-summary">
              <div><dt>Neto estimado</dt><dd>{formatClp(cart.actual_price)}</dd></div>
              <div><dt>Impuesto (15%)</dt><dd>{formatClp(taxEstimate)}</dd></div>
              <div className="cart-summary__total">
                <dt>Total estimado</dt>
                <dd>{formatClp(cart.actual_price + taxEstimate)}</dd>
              </div>
            </dl>
            <button
              className="card-action"
              type="button"
              disabled={cart.products.length === 0 || checkoutLoading || !isLoaded}
              onClick={checkout}
            >
              {checkoutLoading
                ? "Registrando compra..."
                : isSignedIn
                  ? "Finalizar compra"
                  : "Iniciar sesión para comprar"}
            </button>
            {cart.checkoutStatus === "failed" && (
              <p className="inline-error" role="alert">{cart.checkoutError}</p>
            )}
            {cart.createdReceipt && (
              <div className="checkout-success" role="status">
                <strong>Compra registrada por {formatClp(cart.createdReceipt.total_amount)}.</strong>
                <span>La emisión SII quedó en proceso.</span>
                <Link to={`/receipts/${cart.createdReceipt.id}`}>
                  Ver boleta #{cart.createdReceipt.id}
                </Link>
              </div>
            )}
          </aside>
        </div>
      )}
    </section>
  );
}
