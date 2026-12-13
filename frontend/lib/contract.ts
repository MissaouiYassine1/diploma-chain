// Interaction avec le contrat DiplomaRegistry depuis le navigateur.
// Les transactions (émission, révocation) sont signées par MetaMask : aucune clé privée n'est stockée ici.
import { BrowserProvider, Contract, type JsonRpcSigner } from "ethers";

const ABI = [
  "function UNIVERSITY_ROLE() view returns (bytes32)",
  "function issueDiploma(string diplomaId, bytes32 documentHash)",
  "function revokeDiploma(string diplomaId)",
  "function getDiploma(string diplomaId) view returns (bytes32 documentHash, address issuer, uint64 issuedAt, bool revoked, bool exists)",
];

const CONTRACT_ADDRESS = process.env.NEXT_PUBLIC_CONTRACT_ADDRESS ?? "";
const EXPECTED_CHAIN_ID = Number(process.env.NEXT_PUBLIC_CHAIN_ID ?? "31337");

/** Demande l'accès à MetaMask et vérifie que le réseau est le bon. Renvoie null si MetaMask est absent. */
export async function connectWallet(): Promise<JsonRpcSigner | null> {
  if (typeof window === "undefined" || !window.ethereum) {
    return null;
  }
  const provider = new BrowserProvider(window.ethereum);
  await provider.send("eth_requestAccounts", []);
  const network = await provider.getNetwork();
  if (Number(network.chainId) !== EXPECTED_CHAIN_ID) {
    throw new Error(
      `Mauvais réseau dans MetaMask : chaîne ${network.chainId}, attendue ${EXPECTED_CHAIN_ID}`,
    );
  }
  return provider.getSigner();
}

async function contractWithSigner(): Promise<Contract> {
  if (!CONTRACT_ADDRESS) {
    throw new Error("NEXT_PUBLIC_CONTRACT_ADDRESS n'est pas défini");
  }
  const signer = await connectWallet();
  if (!signer) {
    throw new Error("MetaMask est introuvable ou la connexion a été refusée");
  }
  return new Contract(CONTRACT_ADDRESS, ABI, signer);
}

/** Enregistre l'empreinte d'un diplôme. Renvoie le hash de la transaction une fois minée. */
export async function issueDiploma(diplomaId: string, sha256Hex: string): Promise<string> {
  const contract = await contractWithSigner();
  const tx = await contract.issueDiploma(diplomaId, `0x${sha256Hex}`);
  await tx.wait();
  return tx.hash;
}

/** Révoque un diplôme. Seule l'université qui l'a émis peut le faire. */
export async function revokeDiploma(diplomaId: string): Promise<string> {
  const contract = await contractWithSigner();
  const tx = await contract.revokeDiploma(diplomaId);
  await tx.wait();
  return tx.hash;
}
