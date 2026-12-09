import type { NextConfig } from "next";

const config: NextConfig = {
  output: "standalone",
  poweredByHeader: false,
  typescript: { ignoreBuildErrors: process.env.COCKPIT_TYPES_CHECKED === "1" },
  experimental: { cpus: 1, webpackMemoryOptimizations: true },
  async redirects() {
    return [
      { source: "/security", destination: "/account/settings/security", permanent: true },
      { source: "/security/passkeys/:path*", destination: "/account/settings/security/:path*", permanent: true },
      { source: "/security/credentials/:path*", destination: "/account/settings/crypto/:path*", permanent: true },
    ];
  },
  async headers() {
    return [{
      source: "/:path*",
      headers: [
        { key: "X-Content-Type-Options", value: "nosniff" },
        { key: "X-Frame-Options", value: "DENY" },
        { key: "Referrer-Policy", value: "same-origin" },
        { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" }
      ]
    }];
  }
};
export default config;
