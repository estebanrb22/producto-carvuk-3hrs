const clpFormatter = new Intl.NumberFormat("es-CL", {
  style: "currency",
  currency: "CLP",
  maximumFractionDigits: 0,
});

const dateFormatter = new Intl.DateTimeFormat("es-CL", {
  dateStyle: "medium",
  timeStyle: "short",
});

export function formatClp(amount: number): string {
  return clpFormatter.format(amount);
}

export function formatReceiptDate(value: string): string {
  return dateFormatter.format(new Date(value));
}
