"use client";

import { useState } from "react";
import Notice from "@/components/Notice";
import { buttonClass, cardClass, inputClass, labelClass, panelClass } from "@/components/ui";
import { errorMessage } from "@/lib/api";
import { connectWallet, revokeDiploma } from "@/lib/contract";

export default function RevokePage() {
  const [diplomaId, setDiplomaId] = useState("");
  const [transactionHash, setTransactionHash] = useState<string | null>(null);
  const [walletAddress, setWalletAddress] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!diplomaId.trim()) return;

    setBusy(true);
    setError(null);
    setTransactionHash(null);
    try {
      const signer = await connectWallet();
      if (!signer) throw new Error("MetaMask est introuvable ou la connexion a été refusée.");
      setWalletAddress(await signer.getAddress());

      setTransactionHash(await revokeDiploma(diplomaId.trim()));
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <main className={cardClass}>
      <div className={panelClass}>
        <h1 className="mb-6 text-2xl font-bold tracking-tight">Révoquer un diplôme</h1>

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
          </div>

          <p className="text-xs text-gray-500">
            Seul le compte qui a émis le diplôme peut le révoquer. La révocation est définitive.
          </p>

          {error && <Notice kind="error">{error}</Notice>}
          {transactionHash && (
            <Notice kind="success">
              Diplôme révoqué. Transaction : <span className="break-all font-mono text-xs">{transactionHash}</span>
            </Notice>
          )}

          <button type="submit" disabled={busy || !diplomaId.trim()} className={buttonClass}>
            {busy
              ? "En cours…"
              : walletAddress
                ? `Révoquer (compte …${walletAddress.slice(-4)})`
                : "Connecter MetaMask et révoquer"}
          </button>
        </form>
      </div>
    </main>
  );
}
