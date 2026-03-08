# Frontend Dockerfile
FROM node:20-alpine AS base
ENV NODE_ENV=production
WORKDIR /app

# Enable corepack and pin pnpm version
RUN corepack enable && corepack prepare pnpm@8.14.3 --activate

# Install dependencies with caching
COPY package.json pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile

# Copy source and build
COPY . .
RUN pnpm build

# Runtime image
FROM node:20-alpine AS runtime
ENV NODE_ENV=production
WORKDIR /app

RUN corepack enable && corepack prepare pnpm@8.14.3 --activate

# Copy only what is needed to run
COPY --from=base /app/node_modules ./node_modules
COPY --from=base /app/.next ./.next
COPY --from=base /app/public ./public
COPY --from=base /app/src ./src
COPY --from=base /app/vitest.config.ts ./
COPY --from=base /app/tsconfig.json ./
COPY package.json pnpm-lock.yaml ./

EXPOSE 3000
CMD ["pnpm", "start"]
