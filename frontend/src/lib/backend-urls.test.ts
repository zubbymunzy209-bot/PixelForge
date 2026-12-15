import { resolveBackendUrls } from "./backend-urls";

describe("resolveBackendUrls", () => {
  const pages = "https://pixelforge.pages.dev";

  it("uses explicit https + wss backend URLs", () => {
    const r = resolveBackendUrls({
      httpUrl: "https://api.up.railway.app/",
      wsUrl: "wss://api.up.railway.app",
      pageOrigin: pages,
    });
    expect(r).toEqual({
      http: "https://api.up.railway.app",
      ws: "wss://api.up.railway.app",
      explicit: true,
    });
  });

  it("derives wss from an https-only config", () => {
    const r = resolveBackendUrls({ httpUrl: "https://api.example.com", pageOrigin: pages });
    expect(r.ws).toBe("wss://api.example.com");
  });

  it("derives https from a wss-only config", () => {
    const r = resolveBackendUrls({ wsUrl: "wss://api.example.com", pageOrigin: pages });
    expect(r.http).toBe("https://api.example.com");
  });

  it("upgrades an insecure ws:// to wss:// on an https page", () => {
    const r = resolveBackendUrls({
      httpUrl: "https://api.example.com",
      wsUrl: "ws://api.example.com",
      pageOrigin: pages,
    });
    expect(r.ws).toBe("wss://api.example.com");
  });

  it("keeps ws:// for loopback on an https page", () => {
    const r = resolveBackendUrls({ wsUrl: "ws://127.0.0.1:7001", pageOrigin: pages });
    expect(r.ws).toBe("ws://127.0.0.1:7001");
  });

  it("falls back to the page origin (dev proxy) and reports non-explicit", () => {
    const r = resolveBackendUrls({ pageOrigin: "http://localhost:5173" });
    expect(r).toEqual({
      http: "http://localhost:5173",
      ws: "ws://localhost:5173",
      explicit: false,
    });
  });
});
