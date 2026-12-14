#!/usr/bin/env bash
# Lance les 4 nœuds Besu IBFT2 directement sur la machine (sans Docker).
# Usage : ./run-local-nodes.sh start   (démarre et attend que les nœuds produisent des blocs)
#         ./run-local-nodes.sh stop
# Mêmes ports RPC que docker-compose.quorum.yml (20000, 20002, 20004, 20006)
# et des pairs joints sur 127.0.0.1. Nécessite le binaire Besu (BESU_BIN) et Java 17+.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
BESU_BIN="${BESU_BIN:-besu}"
DATA_DIR="${QUORUM_LOCAL_DATA:-/tmp/diploma-quorum}"
GENESIS="$HERE/network/genesis.json"

start() {
  mkdir -p "$DATA_DIR/logs"
  local enode0
  enode0="$(sed 's/^0x//' "$HERE/network/node-0/key.pub")"
  for i in 0 1 2 3; do
    local boot=()
    if [ "$i" -ne 0 ]; then boot=("--bootnodes=enode://${enode0}@127.0.0.1:30303"); fi
    "$BESU_BIN" --data-path="$DATA_DIR/node-$i" \
      --genesis-file="$GENESIS" \
      --node-private-key-file="$HERE/network/node-$i/key" \
      --network-id=1337 \
      --rpc-http-enabled --rpc-http-host=127.0.0.1 --rpc-http-port=$((20000 + 2 * i)) \
      --rpc-http-api=ETH,NET,WEB3,IBFT,TXPOOL,ADMIN --rpc-http-cors-origins=all \
      --host-allowlist='*' --p2p-host=127.0.0.1 --p2p-port=$((30303 + i)) \
      --min-gas-price=0 --revert-reason-enabled \
      "${boot[@]}" > "$DATA_DIR/logs/node-$i.log" 2>&1 &
    echo $! > "$DATA_DIR/node-$i.pid"
  done
  for _ in $(seq 1 60); do
    if curl -s -m 2 -X POST -H 'Content-Type: application/json' \
      --data '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}' \
      http://127.0.0.1:20000 | grep -q '"result"'; then
      echo "Réseau Quorum démarré (RPC : http://127.0.0.1:20000, 20002, 20004, 20006)."
      return 0
    fi
    sleep 1
  done
  echo "Le réseau n'a pas répondu, voir $DATA_DIR/logs" >&2
  return 1
}

stop() {
  for i in 0 1 2 3; do
    if [ -f "$DATA_DIR/node-$i.pid" ]; then
      kill "$(cat "$DATA_DIR/node-$i.pid")" 2>/dev/null || true
      rm -f "$DATA_DIR/node-$i.pid"
    fi
  done
  echo "Nœuds arrêtés."
}

case "${1:-}" in
  start) start ;;
  stop) stop ;;
  *) echo "Usage : $0 start|stop" >&2; exit 2 ;;
esac
