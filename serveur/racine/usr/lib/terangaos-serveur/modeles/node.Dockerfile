FROM docker.io/library/node:@NODE@-slim
WORKDIR /app
COPY . .
RUN if [ -f package-lock.json ]; then npm ci; \
    elif [ -f pnpm-lock.yaml ]; then npx --yes pnpm install --frozen-lockfile; \
    elif [ -f yarn.lock ]; then yarn install --frozen-lockfile; \
    else npm install; fi
RUN npm run build --if-present && chown -R node:node /app
ENV NODE_ENV=production
USER node
EXPOSE 8080
CMD ["npm", "start"]
