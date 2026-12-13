// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {AccessControl} from "@openzeppelin/contracts/access/AccessControl.sol";

/**
 * @title DiplomaRegistry
 * @notice Registre minimal d'empreintes SHA-256 de diplômes, sur Ethereum Sepolia.
 * @dev Seule l'empreinte est stockée, jamais le PDF ni de donnée personnelle.
 *      - Émettre : réservé aux comptes ayant UNIVERSITY_ROLE.
 *      - Révoquer : réservé à l'université qui a émis le diplôme.
 *      - Lire : public.
 */
contract DiplomaRegistry is AccessControl {
    /// @notice Rôle des comptes universitaires autorisés à émettre des diplômes.
    bytes32 public constant UNIVERSITY_ROLE = keccak256("UNIVERSITY_ROLE");

    /// @notice L'identifiant du diplôme est vide.
    error EmptyDiplomaId();
    /// @notice L'empreinte fournie est nulle.
    error EmptyHash();
    /// @notice Un diplôme avec cet identifiant existe déjà.
    error DiplomaAlreadyExists();
    /// @notice Aucun diplôme ne correspond à cet identifiant.
    error DiplomaNotFound();
    /// @notice L'appelant n'est pas l'université qui a émis le diplôme.
    error NotIssuer();

    /// @notice Données stockées pour un diplôme.
    struct Diploma {
        bytes32 documentHash; // SHA-256 du PDF, sur 32 octets
        address issuer;       // compte de l'université émettrice
        uint64 issuedAt;      // date d'émission (timestamp Unix)
        bool revoked;         // statut de révocation
        bool exists;          // distingue un diplôme absent d'un diplôme enregistré
    }

    /// @dev Clé = keccak256(bytes(diplomaId)).
    mapping(bytes32 => Diploma) private diplomas;

    /// @notice Émis lors de l'émission d'un diplôme.
    event DiplomaIssued(
        bytes32 indexed key,
        string diplomaId,
        bytes32 documentHash,
        address indexed issuer
    );

    /// @notice Émis lors de la révocation d'un diplôme.
    event DiplomaRevoked(
        bytes32 indexed key,
        string diplomaId,
        address indexed issuer
    );

    /// @notice Le déployeur devient administrateur (il peut accorder UNIVERSITY_ROLE).
    constructor() {
        _grantRole(DEFAULT_ADMIN_ROLE, msg.sender);
    }

    /**
     * @notice Enregistre un diplôme.
     * @param diplomaId Identifiant pseudonymisé, par exemple "DIP-2026-0001".
     * @param documentHash SHA-256 du fichier PDF.
     * @dev Revert : EmptyDiplomaId, EmptyHash, DiplomaAlreadyExists, ou AccessControl si le rôle manque.
     */
    function issueDiploma(string calldata diplomaId, bytes32 documentHash)
        external
        onlyRole(UNIVERSITY_ROLE)
    {
        if (bytes(diplomaId).length == 0) revert EmptyDiplomaId();
        if (documentHash == bytes32(0)) revert EmptyHash();

        bytes32 key = keccak256(bytes(diplomaId));
        if (diplomas[key].exists) revert DiplomaAlreadyExists();

        diplomas[key] = Diploma({
            documentHash: documentHash,
            issuer: msg.sender,
            issuedAt: uint64(block.timestamp),
            revoked: false,
            exists: true
        });

        emit DiplomaIssued(key, diplomaId, documentHash, msg.sender);
    }

    /**
     * @notice Révoque un diplôme. Seul l'émetteur d'origine peut le faire.
     * @param diplomaId Identifiant du diplôme à révoquer.
     * @dev Revert : DiplomaNotFound ou NotIssuer.
     */
    function revokeDiploma(string calldata diplomaId) external {
        bytes32 key = keccak256(bytes(diplomaId));
        Diploma storage d = diplomas[key];
        if (!d.exists) revert DiplomaNotFound();
        if (d.issuer != msg.sender) revert NotIssuer();

        d.revoked = true;
        emit DiplomaRevoked(key, diplomaId, msg.sender);
    }

    /**
     * @notice Lit les informations d'un diplôme. Ne revert pas si le diplôme est inconnu.
     * @param diplomaId Identifiant du diplôme.
     * @return documentHash Empreinte SHA-256 (zéro si inconnu).
     * @return issuer Émetteur (adresse zéro si inconnu).
     * @return issuedAt Date d'émission (0 si inconnu).
     * @return revoked Vrai si le diplôme est révoqué.
     * @return exists Vrai si le diplôme a été émis.
     */
    function getDiploma(string calldata diplomaId)
        external
        view
        returns (bytes32 documentHash, address issuer, uint64 issuedAt, bool revoked, bool exists)
    {
        Diploma storage d = diplomas[keccak256(bytes(diplomaId))];
        return (d.documentHash, d.issuer, d.issuedAt, d.revoked, d.exists);
    }
}
