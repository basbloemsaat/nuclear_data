# Builds the site the way CI does (.github/workflows/deploy.yml, ADR 0007) and serves it
# with nginx. For viewing locally; the public site is deployed to GitHub Pages.

# 1. Data: the Python pipeline checks the input's SHA-256 and writes JSON and the schema.
FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim AS data
WORKDIR /repo
COPY pyproject.toml uv.lock README.md ./
COPY packages packages
COPY data_sources data_sources
RUN uv sync --locked --no-dev \
	&& uv run --no-sync nuclear-data-schema \
	&& uv run --no-sync nubase-2020 \
	&& uv run --no-sync nubase-2026

# 2. Site: prepare the data, generate types, build the static files.
FROM node:24-bookworm-slim AS site
WORKDIR /repo/app
COPY app/package.json app/package-lock.json ./
RUN npm ci
COPY app ./
COPY --from=data /repo/packages/nuclear-data-schema/dist /repo/packages/nuclear-data-schema/dist
COPY --from=data /repo/data_sources /repo/data_sources
RUN npm run data && npm run build

# 3. Serve.
FROM nginx:stable-alpine
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=site /repo/app/build /usr/share/nginx/html
