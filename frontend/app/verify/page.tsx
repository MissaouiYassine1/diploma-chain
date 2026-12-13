"use client";

import { useState } from "react";
import Notice from "@/components/Notice";
import { buttonClass, cardClass, inputClass, labelClass, panelClass } from "@/components/ui";
import { errorMessage, verifyPDF, type VerifyResponse } from "@/lib/api";
import { STATUS_COLORS, STATUS_LABELS, STATUS_MESSAGES } from "@/lib/status";

export default function VerifyPage() {
  const [diplomaId, setDiplomaId] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<VerifyResponse | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file || !diplomaId.trim()) return;

    setBusy(true);
    setError(null);
    setResult(null);
    try {
      setResult(await verifyPDF(file, diplomaId.trim()));
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <main className={cardClass}>
      <div className={panelClass}>
        <h1 className="mb-6 text-2xl font-bold tracking-tight">Vérifier un diplôme</h1>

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

          {error && <Notice kind="error">{error}</Notice>}

          <button type="submit" disabled={busy || !file || !diplomaId.trim()} className={buttonClass}>
            {busy ? "Vérification…" : "Vérifier"}
          </button>
        </form>

        {result && (
          <section
            className="mt-8 rounded-xl border-t-4 bg-gray-50 p-6 dark:bg-gray-900"
            style={{ borderColor: STATUS_COLORS[result.status] ?? "#607d8b" }}
            aria-live="polite"
          >
            <h2 className="text-xl font-bold" style={{ color: STATUS_COLORS[result.status] }}>
              {STATUS_LABELS[result.status] ?? result.status}
            </h2>
            <p className="mb-6 text-sm text-gray-600 dark:text-gray-400">{STATUS_MESSAGES[result.status]}</p>

            <dl className="space-y-4 text-sm">
              <Field label="Empreinte calculée (PDF fourni)" value={result.computed_hash} mono />
              <Field label="Empreinte enregistrée (blockchain)" value={result.onchain_hash || "—"} mono />
              <Field label="Émetteur" value={result.issuer || "—"} mono />
              <Field
                label="Date d'émission"
                value={result.issued_at ? new Date(result.issued_at * 1000).toLocaleString("fr-FR") : "—"}
              />
              <Field label="Révoqué" value={result.revoked ? "Oui" : "Non"} />
            </dl>
          </section>
        )}
      </div>
    </main>
  );
}

function Field({ label, value, mono = false }: { label: string; value: string; mono?: boolean }) {
  return (
    <div>
      <dt className="mb-1 text-xs text-gray-500">{label}</dt>
      <dd className={`break-all ${mono ? "font-mono text-xs" : "font-medium"}`}>{value}</dd>
    </div>
  );
}
