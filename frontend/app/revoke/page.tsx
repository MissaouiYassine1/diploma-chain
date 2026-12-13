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
    <div className="max-w-2xl mx-auto p-6">
      <h1 className="text-2xl font-bold mb-6">Révoquer un diplôme</h1>

      <div className="mb-4">
        <label className="block text-sm font-medium mb-2">Identifiant du diplôme</label>
        <input
          value={diplomaId}
          onChange={(e) => setDiplomaId(e.target.value)}
          placeholder="ex: DIP-2026-0001"
          className="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        />
      </div>

      <div>
        <button
          onClick={handleRevoke}
          disabled={connecting || !diplomaId.trim()}
          className={`px-4 py-2 rounded text-white font-medium transition-colors ${connecting ? "opacity-50 cursor-not-allowed" : "bg-red-600 hover:bg-red-500"}`}
        >
          {connecting
            ? "En cours..."
            : walletAddress
            ? `Révoquer (${walletAddress.slice(-4)}...)`
            : "Connecter MetaMask et révoquer"}
        </button>
      </div>
    </div>
  );
}