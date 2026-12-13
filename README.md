# DiplomaChain

## Project for recording diploma hashes on Ethereum Sepolia

DiplomaChain allows a university to record the SHA-256 fingerprint of a diploma on the Ethereum Sepolia test blockchain. Employers can then upload the PDF and verify in seconds if it is authentic, falsified, revoked, or unknown.

Only the fingerprint is published. The PDF and personal data never leave the controlled environment.

## Quick Start

```bash
# With Docker (recommended)
docker compose up --build

# Without Docker
# 1. Start a local Hardhat node
npx hardhat node

# 2. Deploy the contract
cd contracts
npx hardhat run scripts/deploy.js --network hardhat

# 3. Start the backend
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000

# 4. Start the frontend
cd frontend
npm install
npm run dev
```