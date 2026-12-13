import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "DiplomaChain",
  description: "Vérification d'authenticité de diplômes par blockchain",
};

const links = [
  { href: "/issue", label: "Émettre" },
  { href: "/verify", label: "Vérifier" },
  { href: "/revoke", label: "Révoquer" },
];

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="fr" className="h-full antialiased">
      <body className="min-h-full flex flex-col">
        <header className="border-b border-gray-200 dark:border-gray-800">
          <nav className="mx-auto flex max-w-2xl items-center justify-between p-4">
            <Link href="/" className="font-bold tracking-tight">
              DiplomaChain
            </Link>
            <ul className="flex gap-4 text-sm">
              {links.map((l) => (
                <li key={l.href}>
                  <Link href={l.href} className="text-blue-600 hover:underline dark:text-blue-400">
                    {l.label}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>
        </header>
        {children}
      </body>
    </html>
  );
}
