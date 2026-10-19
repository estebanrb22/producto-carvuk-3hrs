import { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";

import { loadReadiness } from "../reducers/healthReducer";
import type { AppDispatch, RootState } from "../store";

export default function StatusView() {
  const dispatch = useDispatch<AppDispatch>();
  const { data, error, requestStatus } = useSelector(
    (state: RootState) => state.health,
  );

  useEffect(() => {
    const controller = new AbortController();
    void dispatch(loadReadiness(controller.signal));

    return () => controller.abort();
  }, [dispatch]);

  return (
    <section className="content-card">
      <p className="eyebrow">Infrastructure</p>
      <h1>System status.</h1>
      <p className="description">
        This view dispatches a Redux thunk that verifies the API and its database
        connection.
      </p>
      <div className={`status status--${requestStatus}`} role="status">
        <span className="status__dot" aria-hidden="true" />
        {(requestStatus === "idle" || requestStatus === "loading") &&
          "Checking services"}
        {requestStatus === "ready" &&
          `System ready: database ${data?.database}`}
        {requestStatus === "failed" && (error ?? "Services unavailable")}
      </div>
    </section>
  );
}
