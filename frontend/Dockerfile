# =========================
# Build stage
# =========================
FROM node:22-alpine AS build
WORKDIR /app

# Installer dépendances
COPY package*.json ./
RUN npm install

# Copier le code
COPY . .

# Build production (crée /app/dist)
RUN npm run build

# =========================
# Runtime stage (nginx)
# =========================
FROM nginx:alpine

# Frontend statique
COPY --from=build /app/dist /usr/share/nginx/html

# Health endpoint: /health => 200
RUN printf 'ok\n' > /usr/share/nginx/html/health

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
