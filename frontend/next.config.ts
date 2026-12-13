import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Produit un serveur autonome (.next/standalone/server.js) pour l'image Docker
  output: "standalone",
};

export default nextConfig;
