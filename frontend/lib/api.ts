const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface HashResponse {
  sha256: string;
  size: number;
}

export interface VerifyResponse {
  status: string;
  diploma_id: string;
  computed_hash: string;
  onchain_hash: string;
  issuer: string;
  issued_at: number;
  revoked: boolean;
}

export type DiplomaInfo = VerifyResponse;

/** Lève une Error avec le message `detail` de l'API, ou un message par défaut si la réponse n'est pas du JSON. */
async function parse<T>(response: Response, fallback: string): Promise<T> {
  if (!response.ok) {
    let detail: string | undefined;
    try {
      const body = (await response.json()) as { detail?: unknown };
      if (typeof body.detail === "string") detail = body.detail;
    } catch {
      // réponse non JSON (proxy, erreur 500 brute) : on garde le message par défaut
    }
    throw new Error(detail || fallback);
  }
  return (await response.json()) as T;
}

export async function hashPDF(file: File): Promise<HashResponse> {
  const formData = new FormData();
  formData.append("file", file);
  const response = await fetch(`${API_BASE}/api/v1/hash`, { method: "POST", body: formData });
  return parse<HashResponse>(response, "Erreur lors du calcul du hash");
}

export async function verifyPDF(file: File, diplomaId: string): Promise<VerifyResponse> {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("diploma_id", diplomaId);
  const response = await fetch(`${API_BASE}/api/v1/verify`, { method: "POST", body: formData });
  return parse<VerifyResponse>(response, "Erreur lors de la vérification");
}

export async function getDiploma(diplomaId: string): Promise<DiplomaInfo> {
  const response = await fetch(`${API_BASE}/api/v1/diplomas/${encodeURIComponent(diplomaId)}`);
  return parse<DiplomaInfo>(response, "Erreur lors de la récupération du diplôme");
}

/** Message lisible à partir d'une erreur inconnue (catch). */
export function errorMessage(error: unknown): string {
  if (error instanceof Error) return error.message;
  if (typeof error === "string") return error;
  return "Erreur inconnue";
}
