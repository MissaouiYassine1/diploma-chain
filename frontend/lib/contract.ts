import { ethers } from "ethers";

export interface DiplomaRecord {
  documentHash: string;
  issuer: string;
  issuedAt: number;
  revoked: boolean;
  exists: boolean;
}

export interface ContractActions {
  issueDiploma: (diplomaId: string, documentHash: string) => Promise<string>;
  revokeDiploma: (diplomaId: string) => Promise<string>;
  getDiploma: (diplomaId: string) => Promise<DiplomaRecord>;
  connectWallet: () => Promise<ethers.Signer | null>;
  getProvider: () => ethers.BrowserProvider | null;
}

export const connectWallet = async (): Promise<ethers.Signer | null> => {
  if (typeof window.ethereum !== "undefined") {
    try {
      const provider = new ethers.BrowserProvider(window.ethereum);
      await provider.send("eth_requestAccounts", []);
      return provider.getSigner();
    } catch (error) {
      console.error("Erreur de connexion MetaMask :", error);
      return null;
    }
  }
  return null;
};

export const getProvider = (): ethers.BrowserProvider | null => {
  if (typeof window.ethereum !== "undefined") {
    return new ethers.BrowserProvider(window.ethereum);
  }
  return null;
};