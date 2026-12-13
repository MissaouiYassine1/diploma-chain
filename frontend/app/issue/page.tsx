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

      alert(`Diplôme émis ! Hash: ${hashResponse.sha256}\nTransaction: ${txHash}`);
    } catch (error: any) {
      console.error(error);
      alert(`Erreur : ${error.message}`);
    } finally {
      setConnecting(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto p-6">
      <h1 className="text-2xl font-bold mb-6">Émettre un diplôme</h1>

      <div className="mb-4">
        <label className="block text-sm font-medium mb-2">Identifiant du diplôme</label>
        <input
          value={diplomaId}
          onChange={(e) => setDiplomaId(e.target.value)}
          placeholder="ex: DIP-2026-0001"
          className="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        />
      </div>

      <div className="mb-4">
        <label className="block text-sm font-medium mb-2">PDF du diplôme</label>
        <input
          type="file"
          accept=".pdf"
          onChange={handleFileChange}
          className="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        />
        {file && (
          <p className="mt-2 text-sm text-gray-500">
            Fichier sélectionné : {file.name}
          </p>
        )}
      </div>

      {hash && (
        <div className="mb-4 p-4 bg-gray-100 rounded">
          <p className="font-medium">Hash SHA-256 calculé :</p>
          <p className="mt-1 break-all">{hash}</p>
        </div>
      )}

      <div>
        <button
          onClick={handleIssue}
          disabled={connecting || !file || !diplomaId.trim()}
          className={`px-4 py-2 rounded text-white font-medium transition-colors ${connecting ? "opacity-50 cursor-not-allowed" : "bg-blue-600 hover:bg-blue-700"}`}
        >
          {connecting
            ? "En cours..."
            : walletAddress
            ? `Émettre (${walletAddress.slice(-4)}...)`
            : "Connecter MetaMask et émettre"}
        </button>
      </div>
    </div>
  );
}