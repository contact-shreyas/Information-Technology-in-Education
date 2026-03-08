/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  typescript: {
    // Ensure strict type checking
    tsconfigPath: './tsconfig.json',
  },
  env: {
    // Load from .env.local
  },
};

export default nextConfig;
