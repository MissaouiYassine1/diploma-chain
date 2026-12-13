import { describe, it, expect, vi, afterEach } from "vitest";
import { hashPDF, verifyPDF, getDiploma } from "../lib/api";
import { STATUS_LABELS, STATUS_COLORS } from "../lib/status";

describe("Correspondance des statuts", () => {
  it.each([
    ["authentique", "Authentique"],
    ["falsifie", "Falsifié"],
    ["revoque", "Révoqué"],
    ["inconnu", "Inconnu"],
  ])("le statut %s a le libellé %s", (status, label) => {
    expect(STATUS_LABELS[status]).toBe(label);
    expect(STATUS_COLORS[status]).toMatch(/^#[0-9a-f]{6}$/i);
  });
});

describe("Client API", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  const pdf = () => new File(["%PDF-1.4 test"], "d.pdf", { type: "application/pdf" });

  const mockFetch = (status: number, body: unknown) => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: status >= 200 && status < 300,
      status,
      json: async () => body,
    });
    vi.stubGlobal("fetch", fetchMock);
    return fetchMock;
  };

  it("hashPDF envoie le fichier à /api/v1/hash et renvoie l'empreinte", async () => {
    const fetchMock = mockFetch(200, { sha256: "ab".repeat(32), size: 14 });
    const result = await hashPDF(pdf());
    expect(result.sha256).toBe("ab".repeat(32));
    expect(String(fetchMock.mock.calls[0][0])).toContain("/api/v1/hash");
    expect(fetchMock.mock.calls[0][1].method).toBe("POST");
  });

  it("verifyPDF renvoie le statut de l'API", async () => {
    mockFetch(200, { status: "authentique", diploma_id: "DIP-1", computed_hash: "x", onchain_hash: "x", issuer: "0x1", issued_at: 1, revoked: false });
    const result = await verifyPDF(pdf(), "DIP-1");
    expect(result.status).toBe("authentique");
  });

  it("propage le message d'erreur de l'API (400)", async () => {
    mockFetch(400, { detail: "Fichier non valide : ce n'est pas un PDF" });
    await expect(hashPDF(pdf())).rejects.toThrow("ce n'est pas un PDF");
  });

  it("signale une blockchain injoignable (503)", async () => {
    mockFetch(503, { detail: "Blockchain inaccessible" });
    await expect(verifyPDF(pdf(), "DIP-1")).rejects.toThrow("Blockchain inaccessible");
  });

  it("getDiploma renvoie une erreur si le diplôme est inconnu (404)", async () => {
    mockFetch(404, { detail: "Diplôme inconnu" });
    await expect(getDiploma("DIP-X")).rejects.toThrow("Diplôme inconnu");
  });
});
