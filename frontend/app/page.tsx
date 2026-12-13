import Link from "next/link";

export default function Home() {
  return (
    <main className="max-w-2xl mx-auto p-6">
      <h1 className="text-3xl font-bold mb-4">DiplomaChain</h1>
      <p className="mb-8 text-gray-700">
        Une université enregistre l&apos;empreinte SHA-256 d&apos;un diplôme sur la blockchain.
        Un employeur peut ensuite vérifier qu&apos;un PDF est authentique, sans contacter l&apos;université.
      </p>
      <ul className="space-y-3">
        <li><Link className="text-blue-600 underline" href="/issue">Émettre un diplôme (université)</Link></li>
        <li><Link className="text-blue-600 underline" href="/verify">Vérifier un diplôme (employeur)</Link></li>
        <li><Link className="text-blue-600 underline" href="/revoke">Révoquer un diplôme (université)</Link></li>
      </ul>
    </main>
  );
}
