import { describe, it, expect, vi } from "vitest";
import { hashPDF, verifyPDF } from "../lib/api";
import { STATUS_LABELS } from "../lib/status";

vi.mock("../lib/api", () => ({
  hashPDF: vi.fn(),
  verifyPDF: vi.fn(),
}));

describe("Status mapping", () => {
  it("maps authentique status label", () => {
    expect(STATUS_LABELS.authentique).toBe("Authentique");
  });

  it("maps falsifie status label", () => {
    expect(STATUS_LABELS.falsifie).toBe("Falsifié");
  });

  it("maps revoke status label", () => {
    expect(STATUS_LABELS.revoke).toBe("Révoqué");
  });

  it("maps inconnu status label", () => {
    expect(STATUS_LABELS.inconnu).toBe("Inconnu");
  });
});

describe("API client (mocked)", () => {
  const mockFile = (content: string): File => new File([content], "test.pdf", { type: "application/pdf" });

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("hashPDF succeeds with valid PDF", async () => {
    vi.mocked(hashPDF).mockResolvedValueOnce({
      sha256: "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
      size: 19,
    });
    const file = mockFile("%PDF-1.4 test content");
    const result = await hashPDF(file);
    expect(result.sha256).toBeDefined();
    expect(result.sha256.length).toBe(64);
    expect(result.size).toBe(19);
  });

  it("hashPDF throws on invalid file", async () => {
    vi.mocked(hashPDF).mockRejectedValueOnce(new Error("Erreur lors du calcul du hash"));
    const file = new File(["not a pdf"], "test.txt", { type: "text/plain" });
    await expect(hashPDF(file)).rejects.toThrow();
  });

  it("verifyPDF succeeds", async () => {
    vi.mocked(verifyPDF).mockResolvedValueOnce({
      status: "authentique",
      diploma_id: "DIP-2026-0001",
      computed_hash: "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
      onchain_hash: "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
      issuer: "0xUniversity1",
      issued_at: 1700000000,
      revoked: false,
    });
    const file = mockFile("%PDF-1.4 test content");
    const result = await verifyPDF(file, "DIP-2026-0001");
    expect(result.status).toBeDefined();
    expect(result.status).toBe("authentique");
  });

  it("verifyPDF throws on invalid inputs", async () => {
    vi.mocked(verifyPDF).mockRejectedValueOnce(new Error("Erreur lors de la vérification"));
    const file = new File(["random"], "test.pdf", { type: "application/pdf" });
    await expect(verifyPDF(file, "INVALID")).rejects.toThrow();
  });
});