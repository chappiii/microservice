# ---- Frontend Build Stage ----
FROM node:18-alpine AS build

WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm install

# Copy source code
COPY . .

# Build Vite app
RUN npm run build

# ---- Production Stage ----
FROM nginx:alpine

# Copy built files from Vite's dist folder
COPY --from=build /app/dist /usr/share/nginx/html

# Expose Nginx default port
EXPOSE 80

# Run Nginx
CMD ["nginx", "-g", "daemon off;"]
