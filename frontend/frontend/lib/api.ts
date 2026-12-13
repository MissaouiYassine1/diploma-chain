// API client for DiplomaChain backend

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

export interface DiplomaInfo {
  status: string;
  diploma_id: string;
  computed_hash: string;
  onchain_hash: string;
  issuer: string;
  issued_at: number;
  revoked: boolean;
}

export async function hashPDF(file: File): Promise<HashResponse> {
  const formData = new FormData();
  formData.append("file", file);
  
  const response = await fetch(`${API_BASE}/api/v1/hash`, {
    method: "POST",
    body: formData,
  });
  
  if (!response.ok) {
    const errorData = await response.json();
    throw new Error(errorData.detail || "Erreur lors du calcul du hash");
  }
  
  return response.json() as Promise<HashResponse>;
}

export async function verifyPDF(file: File, diplomaId: string): Promise<VerifyResponse> {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("diploma_id", diplomaId);
  
  const response = await fetch(`${API_BASE}/api/v1/verify`, {
    method: "POST",
    body: formData,
  });
  
  if (!response.ok) {
    const errorData = await response.json();
    throw new Error(errorData.detail || "Erreur lors de la vérification");
  }
  
  return response.json() as Promise<VerifyResponse>;
}

export async function getDiploma(diplomaId: string): Promise<DiplomaInfo> {
  const response = await fetch(`${API_BASE}/api/v1/diplomas/${diplomaId}`);
  
  if (!response.ok) {
    const errorData = await response.json();
    throw new Error(errorData.detail || "Erreur lors de la récupération du diplôme");
  }
  
  return response.json() as Promise<DiplomaInfo>;
}