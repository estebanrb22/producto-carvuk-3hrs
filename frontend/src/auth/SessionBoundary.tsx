import { useUser } from "@clerk/react";
import { useEffect, useRef } from "react";
import { useDispatch } from "react-redux";

import { resetCart } from "../reducers/cartReducer";
import { resetReceipts } from "../reducers/receiptReducer";
import type { AppDispatch } from "../store";

export default function SessionBoundary() {
  const dispatch = useDispatch<AppDispatch>();
  const { user } = useUser();
  const previousUserId = useRef<string | undefined>(undefined);
  const currentUserId = user?.id;

  useEffect(() => {
    if (
      previousUserId.current &&
      previousUserId.current !== currentUserId
    ) {
      dispatch(resetCart());
      dispatch(resetReceipts());
    }
    previousUserId.current = currentUserId;
  }, [currentUserId, dispatch]);

  return null;
}
