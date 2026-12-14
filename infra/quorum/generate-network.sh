#!/usr/bin/env bash
# Régénère la configuration du réseau Quorum (genesis IBFT2 + clés des 4 validateurs)
# avec l'outil officiel de Besu. Les clés produites sont des clés de DÉVELOPPEMENT publiques :
# ne jamais les utiliser sur un vrai réseau.
#
# Usage : ./generate-network.sh            (utilise l'image Docker hyperledger/besu:24.3.0)
#         BESU_BIN=/chemin/besu ./generate-network.sh   (binaire local)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
cp "$HERE/ibftConfigFile.json" "$TMP/"

if [ -n "${BESU_BIN:-}" ]; then
  "$BESU_BIN" operator generate-blockchain-config --config-file="$TMP/ibftConfigFile.json" --to="$TMP/out" --private-key-file-name=key
else
  docker run --rm -v "$TMP:/work" -w /work hyperledger/besu:24.3.0 \
    operator generate-blockchain-config --config-file=/work/ibftConfigFile.json --to=/work/out --private-key-file-name=key
fi

rm -rf "$HERE/network"
mkdir -p "$HERE/network"
cp "$TMP/out/genesis.json" "$HERE/network/genesis.json"
i=0
for dir in "$TMP"/out/keys/*/; do
  mkdir -p "$HERE/network/node-$i"
  cp "$dir/key" "$HERE/network/node-$i/key"
  cp "$dir/key.pub" "$HERE/network/node-$i/key.pub"
  i=$((i + 1))
done
echo "Réseau généré dans $HERE/network ($i validateurs)."
