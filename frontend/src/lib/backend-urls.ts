// Pure helpers for resolving the backend URLs. Kept free of import.meta so they
// can be unit tested. See config.ts for how they are wired to Vite env vars.

const LOOPBACK = /^(localhost|127\.0\.0\.1|\[::1\]|0\.0\.0\.0)$/i;

export function stripTrailingSlashes(url: string): string {
  return url.trim().replace(/\/+$/, "");
}

export function httpToWs(url: string): string {
  return url.replace(/^http/i, "ws");
}

export function wsToHttp(url: string): string {
  return url.replace(/^ws/i, "http");
}

function hostOf(url: string): string {
  try {
    return new URL(url).hostname;
  } catch {
    return "";
  }
}

export interface ResolvedBackendUrls {
  http: string;
  ws: string;
  /** True when the URLs came from explicit env vars (not the same-origin fallback). */
  explicit: boolean;
}

/**
 * Resolve backend URLs.
 *  - Either env var alone is enough; the other is derived (http<->ws, https<->wss).
 *  - With neither set, fall back to the page's own origin (works with the Vite
 *    dev proxy; NOT valid for a static host like Cloudflare Pages).
 *  - A page served over https never gets an insecure ws:// socket to a
 *    non-loopback host: it is upgraded to wss:// (browsers block mixed content).
 */
export function resolveBackendUrls(opts: {
  httpUrl?: string;
  wsUrl?: string;
  pageOrigin: string;
}): ResolvedBackendUrls {
  const envHttp = opts.httpUrl ? stripTrailingSlashes(opts.httpUrl) : "";
  const envWs = opts.wsUrl ? stripTrailingSlashes(opts.wsUrl) : "";
  const explicit = Boolean(envHttp || envWs);

  const http = envHttp || (envWs ? wsToHttp(envWs) : opts.pageOrigin);
  let ws = envWs || httpToWs(http);

  const pageIsSecure = opts.pageOrigin.startsWith("https:");
  if (pageIsSecure && /^ws:\/\//i.test(ws) && !LOOPBACK.test(hostOf(ws))) {
    ws = ws.replace(/^ws:/i, "wss:");
  }
  return { http, ws, explicit };
}
