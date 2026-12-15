import { resolveBackendUrls } from "./lib/backend-urls";

// Default to false if set to anything other than "true" or unset
export const IS_RUNNING_ON_CLOUD =
  import.meta.env.VITE_IS_DEPLOYED === "true" || false;

const pageOrigin =
  typeof window !== "undefined"
    ? window.location.origin
    : "http://127.0.0.1:5173";

// Backend URLs come from build-time env vars (public values, never secrets):
//   VITE_HTTP_BACKEND_URL=https://<backend-domain>
//   VITE_WS_BACKEND_URL=wss://<backend-domain>   (optional; derived if omitted)
// With neither set the app uses its own origin, which only works with the Vite
// dev proxy (local development), not on a static host such as Cloudflare Pages.
const resolved = resolveBackendUrls({
  httpUrl: import.meta.env.VITE_HTTP_BACKEND_URL,
  wsUrl: import.meta.env.VITE_WS_BACKEND_URL,
  pageOrigin,
});

export const WS_BACKEND_URL = resolved.ws;
export const HTTP_BACKEND_URL = resolved.http;

// A production build with no backend URL configured would call the static
// host itself. Surface that loudly instead of failing with confusing errors.
export const IS_BACKEND_MISCONFIGURED =
  import.meta.env.PROD && !resolved.explicit;

if (IS_BACKEND_MISCONFIGURED) {
  console.error(
    "PixelForge: VITE_HTTP_BACKEND_URL is not set for this production build. " +
      "Set it (and rebuild) to your backend URL."
  );
}
