# 在 Node 中构建前端，由 Compose 的 web 服务使用 Nginx 托管产物。
FROM node:24-alpine AS build
WORKDIR /site
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ .
RUN npm run build
FROM nginx:alpine
COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /site/dist /usr/share/nginx/html
