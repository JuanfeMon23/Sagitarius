import type { NextConfig } from 'next'

const apiOrigin = process.env.API_ORIGIN
if (!apiOrigin) {
  throw new Error('Falta API_ORIGIN (ver .env.example): origen del backend, solo servidor.')
}

const nextConfig: NextConfig = {
  output: 'standalone',
  transpilePackages: ['virgo'],
  images: {
    remotePatterns: [{ protocol: 'https', hostname: 'raw.githubusercontent.com' }],
  },
  async rewrites() {
    return [{ source: '/api/:path*', destination: `${apiOrigin}/api/:path*` }]
  },
}

export default nextConfig
