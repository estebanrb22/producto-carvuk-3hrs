export type TokenProvider = () => Promise<string | null>;

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly status: number | null,
  ) {
    super(message);
  }
}

async function errorMessage(response: Response, fallback: string): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: string };
    return typeof body.detail === "string" ? body.detail : fallback;
  } catch {
    return fallback;
  }
}

export async function authenticatedRequest<T>(
  path: string,
  getToken: TokenProvider,
  init: RequestInit = {},
  fallbackMessage = "No fue posible completar la solicitud",
): Promise<T> {
  const token = await getToken();
  if (!token) {
    throw new ApiError("Tu sesión expiró. Inicia sesión nuevamente.", 401);
  }

  const headers = new Headers(init.headers);
  headers.set("Authorization", `Bearer ${token}`);
  const response = await fetch(path, { ...init, headers });
  if (!response.ok) {
    throw new ApiError(
      await errorMessage(response, fallbackMessage),
      response.status,
    );
  }

  return response.json() as Promise<T>;
}
