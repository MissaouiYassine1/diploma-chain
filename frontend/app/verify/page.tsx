"use client";

import { useState } from "react";
import { verifyPDF } from "@/lib/api";
import { STATUS_LABELS, STATUS_COLORS } from "@/lib/status";

export default function VerifyPage() {
  const [diplomaId, setDiplomaId] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [verifyResult, setVerifyResult] = useState<
    | {
        status: string;
        computed_hash: string;
        onchain_hash: string;
        issuer: string;
        issued_at: number;
        revoked: boolean;
      }
    | null
  >(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      setFile(selectedFile);
    }
  };

  const handleVerify = async () => {
    if (!file || !diplomaId.trim()) {
      alert("Veuillez remplir tous les champs.");
      return;
    }

    try {
      const result = await verifyPDF(file, diplomaId.trim());
      setVerifyResult(result);
    } catch (error: any) {
      console.error(error);
      alert(`Erreur : ${error.message}`);
    }
  };

  return (
    <div className="min-h-screen bg-background font-sans max-w-2xl mx-auto p-6 sm:p-8">
      <div className="bg-card border rounded-2xl shadow-lg p-8 sm:p-10 w-full">
        <h1 className="text-2xl font-bold text-primary mb-6 tracking-tight">
          Vérifier un diplôme
        </h1>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (file && diplomaId.trim()) {
              handleVerify();
            }
          }}
        >

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-muted-foreground mb-2">
                Identifiant du diplôme
              </label>
              <input
                value={diplomaId}
                onChange={(e) => setDiplomaId(e.target.value)}
                placeholder="ex: DIP-2026-0001"
                required
                className="w-full rounded border bg-input p-3 text-sm text-foreground transition-colors focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                aria-label="Identifiant du diplôme"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-muted-foreground mb-2">
                PDF du diplôme
              </label>
              <input
                type="file"
                accept=".pdf"
                onChange={handleFileChange}
                className="w-full rounded border bg-input p-3 text-sm text-foreground cursor-pointer transition-colors hover:bg-muted focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                aria-label="PDF du diplôme"
              />
              {file && (
                <p className="mt-2 text-xs text-muted-foreground">
                  Fichier sélectionné : {file.name}
                </p>
              )}
            </div>

            <button
              type="submit"
              disabled={!file || !diplomaId.trim()}
              className="w-full rounded bg-primary py-3 text-white font-medium text-primary-foreground transition-colors hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Vérifier
            </button>
          </div>
        </form>

        {verifyResult && (
          <div className="mt-8 bg-background rounded-2xl p-6 border-t-4 border-primary">
            <h2 className="text-xl font-bold text-primary mb-4 capitalize">
              {STATUS_LABELS[verifyResult.status]}
            </h2>

            <div className="grid grid-cols-2 gap-4 mb-6">
              <div>
                <p className="text-sm text-muted-foreground mb-1">Hash calculé</p>
                <p className="font-mono text-sm break-all text-foreground">{verifyResult.computed_hash}</p>
              </div>
              <div>
                <p className="text-sm text-muted-foreground mb-1">Hash on-chain</p>
                <p className="font-mono text-sm break-all text-foreground">{verifyResult.onchain_hash}</p>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-2 text-sm">
              <div>
                <p className="text-xs text-muted-foreground mb-1">Émetteur</p>
                <p className="font-medium text-foreground">{verifyResult.issuer}</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground mb-1">Date d'émission</p>
                <p className="font-medium text-foreground">{verifyResult.issued_at}</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground mb-1">Révocé</p>
                <p className="font-medium text-foreground">
                  {verifyResult.revoked ? "Oui" : "Non"}
                </p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}