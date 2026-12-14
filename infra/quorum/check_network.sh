#!/usr/bin/env bash
# Vérifie que les 4 nœuds Quorum (Besu IBFT2) répondent, qu'ils ont des pairs,
# et qu'ils produisent des blocs (le numéro de bloc doit augmenter entre deux mesures).
# Code de sortie : 0 si tout est OK, 1 sinon.
set -uo pipefail

PORTS=(20000 20002 20004 20006)
WAIT_SECONDS="${CHECK_WAIT_SECONDS:-4}"

rpc() {  # rpc <port> <méthode> : affiche le champ result, ou vide si échec
  curl -s -m 5 -X POST -H 'Content-Type: application/json' \
    --data "{\"jsonrpc\":\"2.0\",\"method\":\"$2\",\"params\":[],\"id\":1}" \
    "http://127.0.0.1:$1" 2>/dev/null | python3 -c 'import sys,json
try:
    print(json.load(sys.stdin).get("result",""))
except Exception:
    print("")'
}

hex2dec() { python3 -c "import sys; v=sys.argv[1]; print(int(v,16) if v else -1)" "$1"; }

declare -A BLOCK1
for port in "${PORTS[@]}"; do BLOCK1[$port]=$(hex2dec "$(rpc "$port" eth_blockNumber)"); done
sleep "$WAIT_SECONDS"

printf "%-8s %-22s %-10s %-10s %-8s\n" "Noeud" "RPC" "Bloc" "Pairs" "Statut"
failures=0
for i in "${!PORTS[@]}"; do
  port=${PORTS[$i]}
  block2=$(hex2dec "$(rpc "$port" eth_blockNumber)")
  peers=$(hex2dec "$(rpc "$port" net_peerCount)")
  if [ "$block2" -lt 0 ]; then
    status="DOWN"; failures=$((failures + 1))
  elif [ "$peers" -lt 1 ]; then
    status="ISOLE"; failures=$((failures + 1))
  elif [ "$block2" -le "${BLOCK1[$port]}" ]; then
    status="BLOQUE"; failures=$((failures + 1))
  else
    status="OK"
  fi
  printf "%-8s %-22s %-10s %-10s %-8s\n" "node-$i" "http://127.0.0.1:$port" "$block2" "$peers" "$status"
done

echo
if [ "$failures" -gt 0 ]; then
  echo "$failures nœud(s) en défaut."
  exit 1
fi
echo "Réseau Quorum sain : 4 nœuds, blocs en progression."
