"use client";

import { useState } from "react";
import Notice from "@/components/Notice";
import { buttonClass, cardClass, inputClass, labelClass, panelClass } from "@/components/ui";
import { errorMessage, hashPDF } from "@/lib/api";
import { connectWallet, issueDiploma } from "@/lib/contract";

export default function IssuePage() {
  const [diplomaId, setDiplomaId] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [hash, setHash] = useState<string | null>(null);
  const [transactionHash, setTransactionHash] = useState<string | null>(null);
  const [walletAddress, setWalletAddress] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file || !diplomaId.trim()) return;

    setBusy(true);
    setError(null);
    setTransactionHash(null);
    try {
      // 1. Empreinte SHA-256 calculée par le backend
      const { sha256 } = await hashPDF(file);
      setHash(sha256);

      // 2. Connexion MetaMask (vérifie aussi le réseau)
      const signer = await connectWallet();
      if (!signer) throw new Error("MetaMask est introuvable ou la connexion a été refusée.");
      setWalletAddress(await signer.getAddress());

      // 3. Transaction signée dans MetaMask
      setTransactionHash(await issueDiploma(diplomaId.trim(), sha256));
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <main className={cardClass}>
      <div className={panelClass}>
        <h1 className="mb-6 text-2xl font-bold tracking-tight">Émettre un diplôme</h1>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="diploma-id" className={labelClass}>
              Identifiant du diplôme
            </label>
            <input
              id="diploma-id"
              value={diplomaId}
              onChange={(e) => setDiplomaId(e.target.value)}
              placeholder="ex : DIP-2026-0001"
              required
              className={inputClass}
            />
            <p className="mt-1 text-xs text-gray-500">Identifiant pseudonymisé : aucune donnée personnelle.</p>
          </div>

          <div>
            <label htmlFor="pdf" className={labelClass}>
              PDF du diplôme
            </label>
            <input
              id="pdf"
              type="file"
              accept=".pdf,application/pdf"
              onChange={(e) => setFile(e.target.files?.[0] ?? null)}
              required
              className={inputClass}
            />
          </div>

          {hash && (
            <div className="rounded-lg bg-gray-100 p-4 dark:bg-gray-900">
              <p className="mb-1 text-sm font-medium">Empreinte SHA-256</p>
              <p className="break-all font-mono text-xs">{hash}</p>
            </div>
          )}

          {error && <Notice kind="error">{error}</Notice>}
          {transactionHash && (
            <Notice kind="success">
              Diplôme émis. Transaction : <span className="break-all font-mono text-xs">{transactionHash}</span>
            </Notice>
          )}

          <button type="submit" disabled={busy || !file || !diplomaId.trim()} className={buttonClass}>
            {busy
              ? "En cours…"
              : walletAddress
                ? `Émettre (compte …${walletAddress.slice(-4)})`
                : "Connecter MetaMask et émettre"}
          </button>
        </form>
      </div>
    </main>
  );
}
