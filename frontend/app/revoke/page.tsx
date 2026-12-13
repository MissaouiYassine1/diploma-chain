"use client";

import { useState } from "react";
import { connectWallet, revokeDiploma } from "@/lib/contract";

export default function RevokePage() {
  const [diplomaId, setDiplomaId] = useState("");
  const [connecting, setConnecting] = useState(false);
  const [transactionHash, setTransactionHash] = useState<string | null>(null);
  const [walletAddress, setWalletAddress] = useState<string | null>(null);

  const handleRevoke = async () => {
    if (!diplomaId.trim() || !window.ethereum) {
      alert("Veuillez entrer un identifiant et connecter MetaMask.");
      return;
    }

    setConnecting(true);
    try {
      const signer = await connectWallet();
      if (!signer) {
        alert("Connexion MetaMask annulée.");
        setConnecting(false);
        return;
      }
      const address = await signer.getAddress();
      setWalletAddress(address);

      const txHash = await revokeDiploma(diplomaId.trim());
      setTransactionHash(txHash);

      alert(`Diplôme révoqué !\nTransaction: ${txHash}`);
    } catch (error: any) {
      console.error(error);
      alert(`Erreur : ${error.message}`);
    } finally {
      setConnecting(false);
    }
  };

  return (
    <div className="min-h-screen bg-background font-sans max-w-2xl mx-auto p-6 sm:p-8">
      <div className="bg-card border rounded-2xl shadow-lg p-8 sm:p-10 max-w-2xl w-full">
        <h1 className="text-2xl font-bold text-primary mb-6 tracking-tight">
          Révoquer un diplôme
        </h1>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (diplomaId.trim() && window.ethereum) {
              handleRevoke();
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
                required
                className="w-full rounded border bg-input p-3 text-sm text-foreground transition-colors focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                aria-label="Identifiant du diplôme"
              />
            </div>

            <div>
              <p className="text-xs text-muted-foreground">
                Seule l'émission du diplôme par le compte original peut le révoquer.
              </p>
            </div>

            <button
              type="submit"
              disabled={connecting || !diplomaId.trim()}
              className=`w-full rounded bg-primary py-3 text-white font-medium text-primary-foreground transition-colors hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed`
            >
              {connecting
                ? "En cours..."
                : walletAddress
                ? `Révoquer (${walletAddress.slice(-4)}...)`
                : "Connecter MetaMask et révoquer"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}