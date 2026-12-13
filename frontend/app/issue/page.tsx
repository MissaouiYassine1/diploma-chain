"use client";

import { useState } from "react";
import { hashPDF } from "@/lib/api";
import { connectWallet, issueDiploma, getDiploma } from "@/lib/contract";
import { STATUS_LABELS, STATUS_COLORS } from "@/lib/status";

export default function IssuePage() {
  const [diplomaId, setDiplomaId] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [hash, setHash] = useState<string | null>(null);
  const [transactionHash, setTransactionHash] = useState<string | null>(null);
  const [connecting, setConnecting] = useState(false);
  const [walletAddress, setWalletAddress] = useState<string | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      setFile(selectedFile);
    }
  };

  const handleIssue = async () => {
    if (!file || !diplomaId.trim() || !window.ethereum) {
      alert("Veuillez remplir tous les champs et connecter MetaMask.");
      return;
    }

    setConnecting(true);
    try {
      // Step 1: Get the SHA-256 hash of the PDF
      const hashResponse = await hashPDF(file);
      setHash(hashResponse.sha256);

      // Step 2: Issue the diploma via MetaMask
      const signer = await connectWallet();
      if (!signer) {
        alert("Connexion MetaMask annulée.");
        setConnecting(false);
        return;
      }
      const address = await signer.getAddress();
      setWalletAddress(address);

      const txHash = await issueDiploma(diplomaId.trim(), hashResponse.sha256);
      setTransactionHash(txHash);

      alert(`Diplôme émis !\nHash: ${hashResponse.sha256}\nTransaction: ${txHash}`);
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
          Émettre un diplôme
        </h1>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (file && diplomaId.trim() && window.ethereum) {
              handleIssue();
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

            {hash && (
              <div className="bg-input rounded p-4 mt-4">
                <p className="text-sm font-medium text-primary mb-1">
                  Hash SHA-256 calculé :
                </p>
                <p className="break-all font-mono text-sm text-foreground">
                  {hash}
                </p>
              </div>
            )}

            {connecting && (
              <p className="mt-2 text-xs text-muted-foreground">
                En cours...
              </p>
            )}
          </div>

          <button
            type="submit"
            disabled={connecting || !file || !diplomaId.trim()}
            className={`w-full rounded bg-primary py-3 text-white font-medium text-primary-foreground transition-colors hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed`}
          >
            {connecting
              ? "En cours..."
              : walletAddress
              ? `Émettre (${walletAddress.slice(-4)}...)`
              : "Connecter MetaMask et émettre"}
          </button>
        </form>
      </div>
    </div>
  );
}