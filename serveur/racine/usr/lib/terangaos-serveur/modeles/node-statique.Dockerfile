FROM docker.io/library/node:@NODE@-slim AS construction
WORKDIR /app
COPY . .
RUN if [ -f package-lock.json ]; then npm ci; \
    elif [ -f pnpm-lock.yaml ]; then npx --yes pnpm install --frozen-lockfile; \
    elif [ -f yarn.lock ]; then yarn install --frozen-lockfile; \
    else npm install; fi
RUN npm run build
# Dossier produit : dist (Vite, Astro, Angular), build (React) ou out (Next)
RUN page=$(find dist build out -name index.html 2>/dev/null | awk '{print length, $0}' | sort -n | head -1 | cut -d' ' -f2-); \
    [ -n "$page" ] || { echo "Aucun index.html dans dist, build ou out"; exit 1; }; \
    cp -r "$(dirname "$page")" /site
FROM docker.io/library/nginx:stable-alpine
COPY .teranga-nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=construction /site /usr/share/nginx/html
EXPOSE 8080
