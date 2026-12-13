# Nœud Hardhat (service "chain") et déploiement (service "deploy").
FROM node:22-alpine
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
EXPOSE 8545
# Commande par défaut : nœud local accessible depuis les autres conteneurs
CMD ["npx", "hardhat", "node", "--hostname", "0.0.0.0", "--port", "8545"]
