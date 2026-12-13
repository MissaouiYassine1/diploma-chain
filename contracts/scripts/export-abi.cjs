// Script d'exportation de l'ABI du contrat Hardhat vers le backend
// Usage: node contracts/scripts/export-abi.js

const fs = require('fs');
const path = require('path');

// Chemin vers l'artefact Hardhat
const artifactPath = path.resolve(__dirname, '../artifacts/contracts/DiplomaRegistry.sol/DiplomaRegistry.json');

// Chemin de sortie vers le backend
const outputPath = path.resolve(__dirname, '../../backend/app/abi/DiplomaRegistry.json');

try {
  // Lire l'artefact
  const artifact = JSON.parse(fs.readFileSync(artifactPath, 'utf8'));

  // Extraire uniquement le champ abi
  const abi = artifact.abi;

  // Écrire l'ABI nettoyée vers le backend
  fs.writeFileSync(outputPath, JSON.stringify({ abi }, null, 2));

  console.log('ABI exported successfully to', outputPath);
} catch (error) {
  console.error('Error exporting ABI:', error.message);
  process.exit(1);
}