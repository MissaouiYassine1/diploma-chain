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
    } catch (error: unknown) {
      console.error(error);
      const message = error instanceof Error ? error.message : String(error);
      alert(`Erreur : ${message}`);
    }
  };

  return (
    <div className="max-w-2xl mx-auto p-6">
      <h1 className="text-2xl font-bold mb-6">Vérifier un diplôme</h1>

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

      {verifyResult && (
        <div className="mt-6 p-6 rounded border" style={{ borderColor: STATUS_COLORS[verifyResult.status] }}>
          <h2 className="text-xl font-bold mb-4 capitalize">{STATUS_LABELS[verifyResult.status]}</h2>
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <p className="text-gray-500 computed_hash_label">Hash calculé</p>
              <p className="mt-1 break-all font-mono">{verifyResult.computed_hash}</p>
            </div>
            <div>
              <p className="text-gray-500 onchain_hash_label">Hash on-chain</p>
              <p className="mt-1 break-all font-mono">{verifyResult.onchain_hash}</p>
            </div>
          </div>
          <div className="mt-4 grid grid-cols-2 gap-2 text-xs">
            <div>
              <p className="text-gray-500">Émetteur</p>
              <p className="mt-1 font-medium">{verifyResult.issuer}</p>
            </div>
            <div>
              <p className="text-gray-500">Date d&apos;émission</p>
              <p className="mt-1">{verifyResult.issued_at}</p>
            </div>
            <div>
              <p className="text-gray-500">Révocé</p>
              <p className="mt-1">{verifyResult.revoked ? "Oui" : "Non"}</p>
            </div>
          </div>
        </div>
      )}

      <button
        onClick={handleVerify}
        disabled={!file || !diplomaId.trim()}
        className="mt-6 px-4 py-2 rounded text-white font-medium transition-colors bg-green-600 hover:bg-green-500"
      >
        Vérifier
      </button>
    </div>
  );
}