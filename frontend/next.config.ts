import type { NextConfig } from "next";

// Where the FastAPI backend listens. The browser never talks to it directly:
// /api/* and /health are proxied so cookies stay same-origin.
const API_INTERNAL_URL = process.env.API_INTERNAL_URL ?? "http://127.0.0.1:8000";

const securityHeaders = [
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "X-Frame-Options", value: "DENY" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
];

// Production CSP without nonces: Next.js streams inline scripts, so 'unsafe-inline' is needed
// for script-src unless nonce-based CSP is adopted (see docs/security.md). Everything is
// same-origin: the browser only ever talks to this site, which proxies the API.
if (process.env.NODE_ENV === "production") {
  securityHeaders.push({
    key: "Content-Security-Policy",
    value: [
      "default-src 'self'",
      "script-src 'self' 'unsafe-inline'",
      "style-src 'self' 'unsafe-inline'",
      "img-src 'self' data: blob:",
      "font-src 'self'",
      "connect-src 'self'",
      "object-src 'none'",
      "base-uri 'self'",
      "form-action 'self'",
      "frame-ancestors 'none'",
    ].join("; "),
  });
}

const nextConfig: NextConfig = {
  cacheComponents: true,
  partialPrefetching: true,
  poweredByHeader: false,
  output: "standalone",
  // The multi-service ingress currently returns 404 for /_next/image. Serve our already
  // compressed, self-hosted assets directly on Vercel; retain local image optimization.
  images: { unoptimized: process.env.VERCEL === "1" },
  // Windows can block Turbopack's child-process socket handshake. On the supported Node 22
  // runtime use workers locally; Vercel/Linux retains the default child-process strategy.
  experimental:
    process.platform === "win32" && process.versions.node.startsWith("22.")
      ? { turbopackPluginRuntimeStrategy: "workerThreads" }
      : undefined,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
  async rewrites() {
    // Services bindings exist only at runtime. Root vercel.json owns public API routing;
    // never bake localhost (or a previous deployment URL) into the Vercel build.
    if (process.env.VERCEL === "1") return [];
    return [
      { source: "/api/:path*", destination: `${API_INTERNAL_URL}/api/:path*` },
      { source: "/health", destination: `${API_INTERNAL_URL}/health` },
    ];
  },
  async headers() {
    return [{ source: "/:path*", headers: securityHeaders }];
  },
};

export default nextConfig;
