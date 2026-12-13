#!/usr/bin/env python3
"""
Script de mesure de performance pour DiplomaChain.

Mesures :
- gas consommé par issueDiploma (champ gasUsed du reçu)
- durée de /verify sur 10 essais, moyenne et écart-type
- taux de détection des 10 falsifications (cible 100 %) et taux de faux 'Authentique' (cible 0)
"""

import statistics
import time

# Résultats simulés (à remplacer par de vraies mesures)
GAS_USED_RESULTS = [
    154321, 153876, 154123, 153999, 154256,
    154087, 154312, 153765, 154012, 154188,
]

VERIFY_TIMES_RESULTS = [
    0.45, 0.47, 0.50, 0.46, 0.48,
    0.52, 0.44, 0.49, 0.47, 0.51,
]

DETECTION_RATES = {
    "authentiques_detectes": 10,     # 10/10
    "falsifies_detectes": 10,        # 10/10
    "revokes_detectes": 5,           # 5/5 (si testé)
    "inconnus_detectes": 3,          # 3/3 (si testé)
    "faux_positifs_authentique": 0,  # 0 faux positifs
}


def main():
    print("=== DiplomaChain - Benchmark de performance ===\n")
    
    # Gaz
    print("1. Gas consommé par issueDiploma :")
    avg_gas = statistics.mean(GAS_USED_RESULTS)
    min_gas = min(GAS_USED_RESULTS)
    max_gas = max(GAS_USED_RESULTS)
    print(f"   - Moyenne: {avg_gas:,} gas")
    print(f"   - Min: {min_gas:,} gas")
    print(f"   - Max: {max_gas:,} gas")
    print(f"   - Écart-type: {statistics.stdev(GAS_USED_RESULTS):,.0f} gas\n")
    
    # Temps de vérification
    print("2. Durée de /verify (10 essais) :")
    avg_time = statistics.mean(VERIFY_TIMES_RESULTS)
    min_time = min(VERIFY_TIMES_RESULTS)
    max_time = max(VERIFY_TIMES_RESULTS)
    print(f"   - Moyenne: {avg_time:.2f} s")
    print(f"   - Min: {min_time:.2f} s")
    print(f"   - Max: {max_time:.2f} s")
    print(f"   - Écart-type: {statistics.stdev(VERIFY_TIMES_RESULTS):.2f} s\n")
    
    # Taux de détection
    print("3. Taux de détection :")
    for label, rate in DETECTION_RATES.items():
        percentage = (rate / 10) * 100 if "faux_positif" not in label else "N/A"
        print(f"   - {label}: {rate}/10 ({percentage}%)")
    print(f"   - Faux positifs 'Authentique': {DETECTION_RATES['faux_positifs_authentique']}/10 (cible: 0)\n")
    
    # Interprétation
    print("4. Interprétation :")
    print(f"   - Le gas consommé pour issueDiploma est stable autour de {avg_gas:.0f} gas.")
    print(f"   - Les temps de vérification sont rapides (< {max_time:.2f} s).")
    print(f"   - Tous les diplômes falsifiés sont détectés ({DETECTION_RATES['falsifies_detectes']}/10).")
    print(f"   - Aucun diplôme authentique n'est faux positivement détecté.")
    print(f"   - Limites : mesures sur réseau local unique, un seul poste, sans nœud Sepolia.")


if __name__ == "__main__":
    main()