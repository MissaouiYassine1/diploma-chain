#!/bin/bash
# Network health-check script for Quorum (Besu) IBFT2 network
# Queries eth_blockNumber and net_peerCount on each RPC endpoint
# Returns 0 if all nodes are healthy, 1 otherwise.

set -euo pipefail

# RPC URLs for the 4 nodes
declare -a RPC_URLS=(
  "http://localhost:20000"
  "http://localhost:20002"
  "http://localhost:20004"
  "http://localhost:20006"
)

# Colours for output (optional, fall back to plain text if not supported)
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Colour

pass=0
fail=0

printf "%-8s %-20s %-12s %-12s\n" "Node" "RPC URL" "Block #" "Peer #"
printf "%-8s %-20s %-12s %-12s\n" "----" "-------" "--------" "--------"

for url in "${RPC_URLS[@]}"; do
  # Extract node number from URL for display
  if [[ "$url" == "http://localhost:20000" ]]; then node_label="0"
  elif [[ "$url" == "http://localhost:20002" ]]; then node_label="1"
  elif [[ "$url" == "http://localhost:20004" ]]; then node_label="2"
  elif [[ "$url" == "http://localhost:20006" ]]; then node_label="3"
  else node_label="?"; fi

  # Query eth_blockNumber with timeout
  block_result=$(curl -s --max-time 5 -X POST --data '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}' "$url" 2>/dev/null || echo '{"error":"request_failed"}')
  
  # Query net_peerCount with timeout
  peer_result=$(curl -s --max-time 5 -X POST --data '{"jsonrpc":"2.0","method":"net_peerCount","params":[],"id":1}' "$url" 2>/dev/null || echo '{"error":"request_failed"}')

  # Parse block number
  if echo "$block_result" | grep -q '"result"'; then
    block_number=$(echo "$block_result" | sed -E 's/.*"result": "([0-9a-fA-F]+)".*/\1/' | xargs printf "%d" 0x)
    status_block="OK"
  else
    block_number=0
    status_block="FAIL"
  fi

  # Parse peer count
  if echo "$peer_result" | grep -q '"result"'; then
    peer_count=$(echo "$peer_result" | sed -E 's/.*"result": "([0-9a-fA-F]+)".*/\1/' | xargs printf "%d")
    status_peer="OK"
  else
    peer_count=0
    status_peer="FAIL"
  fi

  # Colour coding
  if [ "$status_block" = "OK" ] && [ "$status_peer" = "OK" ]; then
    printf "${GREEN}%-8s${NC} %-20s %-12s %-12s\n" "Node $node_label" "$url" "$block_number" "$peer_count"
    ((pass++))
  else
    printf "${RED}%-8s${NC} %-20s %-12s %-12s\n" "Node $node_label" "$url" "$block_number" "$peer_count"
    ((fail++))
  fi
done

printf "\n%s: %d OK, %d FAIL\n" "Summary" "$pass" "$fail"

if [ "$fail" -gt 0 ]; then
  exit 1
fi

exit 0