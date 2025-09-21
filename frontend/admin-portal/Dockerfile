FROM node:18-alpine

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm install --legacy-peer-deps

# Copy source code
COPY . .

# Reinstall dependencies if package.json changed (for volume mounts)
RUN npm install --legacy-peer-deps

# Expose port
EXPOSE 3000

# Start development server
CMD ["npm", "run", "serve"]