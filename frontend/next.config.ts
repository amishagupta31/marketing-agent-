import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  /* The browser talks to this app's own origin and Next proxies to the
     backend, which is what keeps the session cookies first-party and
     HttpOnly. Do not point the browser at the backend directly. */
  async rewrites() {
    return [
      {
        source: "/api/:path*",
        destination: `${process.env.BACKEND_URL ?? "http://localhost:8000"}/api/:path*`,
      },
    ];
  },
  images: {
    remotePatterns: [
      { protocol: "https", hostname: "*.supabase.co" },
      { protocol: "https", hostname: "*.googleusercontent.com" },
    ],
  },
};

export default nextConfig;
