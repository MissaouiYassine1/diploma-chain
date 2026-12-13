import { describe, it, before } from "node:test";
import assert from "node:assert/strict";
import { network } from "hardhat";

const { ethers } = await network.connect();

// Vérifie qu'une transaction est refusée avec l'erreur attendue.
// Hardhat inclut le nom de l'erreur personnalisée dans le message de revert.
async function assertReverts(promise, errorName) {
  await assert.rejects(async () => (await (await promise).wait()), new RegExp(errorName));
}

describe("DiplomaRegistry", () => {
  let registry, admin, university, otherUniversity, stranger;
  const HASH = ethers.sha256(ethers.toUtf8Bytes("contenu du diplôme"));
  const OTHER_HASH = ethers.sha256(ethers.toUtf8Bytes("autre contenu"));

  before(async () => {
    [admin, university, otherUniversity, stranger] = await ethers.getSigners();
    registry = await ethers.deployContract("DiplomaRegistry", [], admin);
    const role = await registry.UNIVERSITY_ROLE();
    await (await registry.grantRole(role, university.address)).wait();
    await (await registry.grantRole(role, otherUniversity.address)).wait();
  });

  describe("émission (issueDiploma)", () => {
    it("refuse l'émission à un compte sans UNIVERSITY_ROLE", async () => {
      await assertReverts(registry.connect(stranger).issueDiploma("DIP-0", HASH), "AccessControlUnauthorizedAccount");
    });

    it("enregistre le diplôme et renvoie les bonnes valeurs", async () => {
      await (await registry.connect(university).issueDiploma("DIP-1", HASH)).wait();
      const [documentHash, issuer, issuedAt, revoked, exists] = await registry.getDiploma("DIP-1");
      assert.equal(documentHash, HASH);
      assert.equal(issuer, university.address);
      assert.ok(Number(issuedAt) > 0);
      assert.equal(revoked, false);
      assert.equal(exists, true);
    });

    it("émet un événement DiplomaIssued", async () => {
      const receipt = await (await registry.connect(university).issueDiploma("DIP-2", HASH)).wait();
      const events = receipt.logs
        .map((log) => {
          try { return registry.interface.parseLog(log); } catch { return null; }
        })
        .filter(Boolean);
      assert.ok(events.some((e) => e.name === "DiplomaIssued" && e.args.diplomaId === "DIP-2"));
    });

    it("refuse un doublon", async () => {
      await assertReverts(registry.connect(university).issueDiploma("DIP-1", OTHER_HASH), "DiplomaAlreadyExists");
    });

    it("refuse un identifiant vide", async () => {
      await assertReverts(registry.connect(university).issueDiploma("", HASH), "EmptyDiplomaId");
    });

    it("refuse une empreinte nulle", async () => {
      await assertReverts(registry.connect(university).issueDiploma("DIP-3", ethers.ZeroHash), "EmptyHash");
    });
  });

  describe("lecture (getDiploma)", () => {
    it("indique exists=false pour un identifiant inconnu, sans revert", async () => {
      const [documentHash, issuer, issuedAt, revoked, exists] = await registry.getDiploma("DIP-INCONNU");
      assert.equal(exists, false);
      assert.equal(documentHash, ethers.ZeroHash);
      assert.equal(issuer, ethers.ZeroAddress);
      assert.equal(Number(issuedAt), 0);
      assert.equal(revoked, false);
    });
  });

  describe("révocation (revokeDiploma)", () => {
    it("refuse la révocation d'un diplôme inconnu", async () => {
      await assertReverts(registry.connect(university).revokeDiploma("DIP-INCONNU"), "DiplomaNotFound");
    });

    it("refuse la révocation par une autre université", async () => {
      await assertReverts(registry.connect(otherUniversity).revokeDiploma("DIP-1"), "NotIssuer");
    });

    it("permet à l'émetteur de révoquer", async () => {
      await (await registry.connect(university).revokeDiploma("DIP-1")).wait();
      const [, , , revoked] = await registry.getDiploma("DIP-1");
      assert.equal(revoked, true);
    });
  });
});
