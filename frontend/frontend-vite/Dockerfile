# Build stage
FROM node:20-slim AS builder

WORKDIR /app

# Copy package.json first to leverage caching
COPY ./package*.json ./
RUN npm install

# Copy the rest of the frontend code
COPY ../../docker/gitlab_image/frontend .

# Build frontend
RUN npm run build

# Production stage
FROM node:20-slim

WORKDIR /app

COPY --from=builder /app /app

ENV CHOKIDAR_USEPOLLING=true

EXPOSE 4173

CMD ["sh", "-c", "npm run preview -- --host 0.0.0.0 --port 4173"]