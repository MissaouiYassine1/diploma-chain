# Résultats de mesure

Ce fichier doit être rempli à partir de **vos** mesures. Aucune valeur n'est écrite à l'avance.

## Procédure

1. Lancez la stack : `docker compose down && docker compose up --build`.
2. Générez le jeu de test (une fois) : `cd backend && python scripts/generate_samples.py`.
3. Émettez les 10 diplômes authentiques du `backend/samples/manifest.json` sur la chaîne locale.
   Le script d'émission n'est pas encore inclus : utilisez l'interface `/issue` ou un script ethers.js.
4. Lancez le benchmark : `cd backend && python scripts/bench.py --api http://localhost:8000 --runs 10`.
5. Recopiez la sortie ci-dessous, en indiquant la date et la machine.

## Résultats mesurés

| Date | Machine | Durée moyenne /verify | Écart-type | Falsifications détectées | Faux « authentique » |
|---|---|---|---|---|---|
| à compléter | à compléter | | | | |

## Interprétation

À rédiger : ce que les chiffres signifient, et leurs limites (réseau local, un seul poste, jeu de test de 10 diplômes).
