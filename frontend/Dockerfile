# Stage 1: Build React application
FROM node:22-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build

# Stage 2: Serve React using Nginx
FROM nginx:alpine

# Copy React production build
COPY --from=build /app/dist /usr/share/nginx/html

# Copy our explicit main Nginx configuration
COPY nginx-main.conf /etc/nginx/nginx.conf

# Copy application server configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]