import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  async redirects() {
    return [
      {
        source: "/checkup",
        destination: "/",
        permanent: false,
      },
      {
        source: "/checkup/:path*",
        destination: "/",
        permanent: false,
      },
      {
        source: "/orion",
        destination: "/",
        permanent: false,
      },
      {
        source: "/teste",
        destination: "/",
        permanent: false,
      },
      {
        source: "/privacidade",
        destination: "/",
        permanent: false,
      },
    ];
  },
};

export default nextConfig;
