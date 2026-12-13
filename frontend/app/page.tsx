import Link from "next/link";

const actions = [
  { href: "/issue", title: "Émettre un diplôme", who: "université", desc: "Enregistre l'empreinte d'un PDF sur la blockchain." },
  { href: "/verify", title: "Vérifier un diplôme", who: "employeur", desc: "Dépose un PDF et obtient son statut." },
  { href: "/revoke", title: "Révoquer un diplôme", who: "université", desc: "Invalide un diplôme précédemment émis." },
];

export default function Home() {
  return (
    <main className="mx-auto w-full max-w-2xl p-6">
      <h1 className="mb-4 text-3xl font-bold">DiplomaChain</h1>
      <p className="mb-8 text-gray-600 dark:text-gray-400">
        Une université enregistre l&apos;empreinte SHA-256 d&apos;un diplôme sur la blockchain. Un employeur peut ensuite
        vérifier qu&apos;un PDF est authentique, sans contacter l&apos;université.
      </p>
      <ul className="grid gap-4 sm:grid-cols-1">
        {actions.map((a) => (
          <li key={a.href}>
            <Link
              href={a.href}
              className="block rounded-xl border border-gray-200 p-4 transition-colors hover:bg-gray-50 dark:border-gray-800 dark:hover:bg-gray-900"
            >
              <span className="font-semibold">{a.title}</span>
              <span className="ml-2 text-xs uppercase tracking-wide text-gray-500">{a.who}</span>
              <span className="mt-1 block text-sm text-gray-600 dark:text-gray-400">{a.desc}</span>
            </Link>
          </li>
        ))}
      </ul>
    </main>
  );
}
