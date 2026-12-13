export const STATUS_LABELS: Record<string, string> = {
  authentique: "Authentique",
  falsifie: "Falsifié",
  revoke: "Révoqué",
  inconnu: "Inconnu",
};

export const STATUS_COLORS: Record<string, string> = {
  authentique: "#4caf50",   // vert
  falsifie: "#f44336",      // rouge
  revoke: "#9c27b0",        // violet
  inconnu: "#607d8b",       // gris
};

export const STATUS_MESSAGES: Record<string, string> = {
  authentique: "Ce diplôme est authentique",
  falsifie: "Ce diplôme a été modifié ou falsifié",
  revoke: "Ce diplôme a été révoqué",
  inconnu: "Ce diplôme est inconnu du registre",
};