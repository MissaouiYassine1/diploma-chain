# DiplomaChain Quorum Network

Local development network consisting of 4 Besu nodes with IBFT2 consensus. Used for testing the multi-agent security extension.

## Prerequisites

- [Docker](https://docs.docker.com/engine/install/) (tested with version 24+)
- [Docker Compose](https://docs.docker.com/compose/install/) (v2+)
- [WSL 2](https://docs.microsoft.com/en-us/windows/wsl/install/) (recommended on Windows)

## Launch the network

```bash
cd infra/quorum
docker compose up -d
```

The network will start with 4 validator nodes. Wait a few seconds for the nodes to agree on the genesis block and start producing blocks.

## RPC Endpoints

Each node exposes an JSON-RPC endpoint on the following ports:

| Node | RPC URL | P2P Port | Purpose |
|------|---------|----------|---------|
| Node 0 | `http://localhost:20000` | 21001 | General usage |
| Node 1 | `http://localhost:20002` | 21001 | General usage |
| Node 2 | `http://localhost:20004` | 21001 | General usage |
| Node 3 | `http://localhost:20006` | 21001 | General usage |

## Node Roles (IBFT2 Validators)

All 4 nodes are equal validators in the IBFT2 consensus group. Each node must be running and participating for the network to produce blocks.

## Stop the network

```bash
cd infra/quorum
docker compose down
```

## Health Check

A script is available at `infra/quorum/check_network.sh` to verify all nodes are responding.

## Genesis Configuration

The network uses IBFT2 consensus with 4 pre-configured validators. The genesis file `genesis.json` defines the validator public keys and voting weights.

## Development Notes

- Node keys are stored in `infra/quorum/node-data/<node-n>/besu/keys/`
- Node data directories are persisted in `infra/quorum/node-data/<node-n>/besu/data/`
- To add more validators, extend the `voters` array in `genesis.json` and add corresponding service entries in `docker-compose.quorum.yml`