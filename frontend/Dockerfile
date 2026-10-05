# syntax=docker/dockerfile:1

# ---- deps: install dependencies once, shared by dev and build stages ----
FROM node:22-slim AS deps
ENV PNPM_HOME=/pnpm
ENV PATH="$PNPM_HOME:$PATH"
RUN corepack enable
WORKDIR /app
COPY package.json pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile

# ---- dev: used by the root docker-compose.yml for local development ----
# (bind-mounts the source over this, runs the Next.js dev server)
FROM deps AS dev
WORKDIR /app
COPY . .
EXPOSE 3000
CMD ["pnpm", "dev"]

# ---- build: compile a production build (standalone output) ----
FROM deps AS build
WORKDIR /app
COPY . .
RUN pnpm build

# ---- runner: slim production image (default/final target) ----
FROM node:22-slim AS runner
ENV NODE_ENV=production
WORKDIR /app

RUN addgroup --system --gid 1001 nodejs \
    && adduser --system --uid 1001 nextjs

# `output: "standalone"` in next.config.ts traces only the files this app
# needs at runtime, so we don't need to copy node_modules or install pnpm
# in the final image.
COPY --from=build /app/public ./public
COPY --from=build --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=build --chown=nextjs:nodejs /app/.next/static ./.next/static

USER nextjs
EXPOSE 3000
ENV PORT=3000
CMD ["node", "server.js"]
