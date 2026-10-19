import { Link } from "react-router";

export default function NotFoundView() {
  return (
    <section className="content-card">
      <p className="eyebrow">404</p>
      <h1>Esta página no está en el carrito.</h1>
      <p className="description">
        La ruta que buscas no existe. <Link to="/">Volver al catálogo</Link>.
      </p>
    </section>
  );
}
