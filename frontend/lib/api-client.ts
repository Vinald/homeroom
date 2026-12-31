// Production images are built without NEXT_PUBLIC_API_URL, so they call the
// API on their own origin (the reverse proxy routes /api to the backend) and
// work on any client's domain. Local dev sets it to the backend's own port.
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "/api/v1";

class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

// Access tokens are short-lived (5 min). Without this, every request made
// after expiry silently 401s: query data goes empty, and anything deriving
// a label from that data (e.g. a Select showing the name for a stored id)
// falls back to its placeholder, which *looks* like state got reset even
// though it didn't. De-duped so concurrent 401s trigger one refresh, not one each.
let refreshPromise: Promise<string | null> | null = null;

async function refreshAccessToken(): Promise<string | null> {
  const refresh = getRefreshToken();
  if (!refresh) return null;

  if (!refreshPromise) {
    refreshPromise = fetch(`${API_BASE_URL}/auth/token/refresh/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh }),
    })
      .then(async (res) => {
        if (!res.ok) {
          clearTokens();
          return null;
        }
        const body = await res.json();
        setTokens(body.access, refresh);
        return body.access as string;
      })
      .catch(() => {
        clearTokens();
        return null;
      })
      .finally(() => {
        refreshPromise = null;
      });
  }
  return refreshPromise;
}

// Shared auth-header + 401-refresh-and-retry logic for both JSON and blob
// requests: request() and requestBlob() differ only in how they read the
// body of the resulting response.
async function fetchWithAuth(
  path: string,
  options: RequestInit & { auth?: boolean; _retried?: boolean } = {}
): Promise<Response> {
  const { auth = true, headers, _retried = false, ...rest } = options;
  const isFormData = rest.body instanceof FormData;
  const finalHeaders: Record<string, string> = {
    ...(isFormData ? {} : { "Content-Type": "application/json" }),
    ...(headers as Record<string, string>),
  };

  if (auth) {
    const token = getAccessToken();
    if (token) finalHeaders["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE_URL}${path}`, { ...rest, headers: finalHeaders });

  if (res.status === 401 && auth && !_retried) {
    const newAccess = await refreshAccessToken();
    if (newAccess) {
      return fetchWithAuth(path, { ...options, headers, _retried: true });
    }
  }

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new ApiError(res.status, body.detail ?? JSON.stringify(body));
  }

  return res;
}

async function request<T>(
  path: string,
  options: RequestInit & { auth?: boolean; _retried?: boolean } = {}
): Promise<T> {
  const res = await fetchWithAuth(path, options);
  if (res.status === 205 || res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

async function requestBlob(
  path: string,
  options: RequestInit & { auth?: boolean; _retried?: boolean } = {}
): Promise<Blob> {
  const res = await fetchWithAuth(path, options);
  return res.blob();
}

// Downloads an authenticated endpoint's response as a file; plain <a href>
// links can't carry the Authorization header, so this fetches the blob
// first and triggers the save via a throwaway, invisible anchor. Every call
// site is a bare onClick with no local error state, so failures are
// surfaced here (alert) rather than silently swallowed.
export async function downloadFile(path: string, filename: string) {
  let blob: Blob;
  try {
    blob = await requestBlob(path);
  } catch (err) {
    alert(`Couldn't download the file: ${errorMessage(err)}`);
    return;
  }
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

const ACCESS_TOKEN_KEY = "sms_access_token";
const REFRESH_TOKEN_KEY = "sms_refresh_token";

export function getAccessToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(ACCESS_TOKEN_KEY);
}

export function getRefreshToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(REFRESH_TOKEN_KEY);
}

export function setTokens(access: string, refresh: string) {
  localStorage.setItem(ACCESS_TOKEN_KEY, access);
  localStorage.setItem(REFRESH_TOKEN_KEY, refresh);
}

export function clearTokens() {
  localStorage.removeItem(ACCESS_TOKEN_KEY);
  localStorage.removeItem(REFRESH_TOKEN_KEY);
}

export function errorMessage(err: unknown): string {
  if (!(err instanceof ApiError)) return "Something went wrong.";
  try {
    const parsed = JSON.parse(err.message);
    if (typeof parsed === "object" && parsed !== null) {
      return Object.entries(parsed)
        .map(([field, msgs]) => `${field}: ${Array.isArray(msgs) ? msgs.join(", ") : msgs}`)
        .join("; ");
    }
  } catch {
    // err.message wasn't JSON (e.g. it was already a `detail` string); fall through.
  }
  return err.message;
}

export const apiClient = { request };
export { ApiError };
