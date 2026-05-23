FROM node:24-slim AS builder

WORKDIR /app

COPY frontend/package.json ./frontend/
COPY contracts ./contracts

WORKDIR /app/frontend
RUN npm install
COPY frontend/ .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/frontend/dist /usr/share/nginx/html
EXPOSE 80
