/**
 * @title DiplomaRegistry
 * @notice Minimal diploma registry on Ethereum Sepolia.
 * @dev Stores SHA-256 hashes of diplomas issued by authorized universities.
 * Only the university account (with UNIVERSITY_ROLE) can issue diplomas.
 * The issuer can revoke a diploma. Public read-only view functions are available.
 */
pragma solidity ^0.8.24;

/**
 * @notice Error raised when the diploma ID is empty.
 */
error EmptyDiplomaId();

/**
 * @notice Error raised when the document hash is empty.
 */
error EmptyHash();

/**
 * @notice Error raised when trying to issue a diploma that already exists.
 */
error DiplomaAlreadyExists();

/**
 * @notice Error raised when trying to get a diploma that does not exist.
 */
error DiplomaNotFound();

/**
 * @notice Error raised when the caller is not the issuer of the diploma.
 */
error NotIssuer();

/**
 * @notice Role for university accounts that can issue diplomas.
 */
enum UniversityRole { UNIVERSITY }

/**
 * @notice Structure representing a stored diploma.
 */
struct Diploma {
    bytes32 documentHash;  // SHA-256 du PDF, sur 32 octets
    address issuer;        // compte de l'université émettrice
    uint64 issuedAt;       // date d'émission (timestamp Unix)
    bool revoked;          // statut de révocation
    bool exists;           // distingue un diplôme absent d'un diplôme enregistré
}

/**
 * @notice Map from pseudonymized diploma key to Diploma struct.
 * @dev The key is keccak256(bytes(diplomaId)) to obscure the diploma ID while
 *     allowing lookup by ID.
 */
mapping(bytes32 => Diploma) private diplomas;

/**
 * @notice Role identifier for university access control.
 * @dev `keccak256("UNIVERSITY_ROLE")` computed at deployment.
 */
bytes32 public constant UNIVERSITY_ROLE = keccak256("UNIVERSITY_ROLE");

/**
 * @notice Emitted when a diploma is issued on-chain.
 * @dev The `key` is `keccak256(bytes(diplomaId))`. The `diplomaId` is the
 *     pseudonymized identifier. The `documentHash` is the SHA-256 of the PDF.
 *     The `issuer` is the address of the university that issued the diploma.
 */
event DiplomaIssued(
    bytes32 indexed key,
    string diplomaId,
    bytes32 documentHash,
    address indexed issuer
);

/**
 * @notice Emitted when a diploma is revoked on-chain.
 * @dev The `key` is `keccak256(bytes(diplomaId))`. The `diplomaId` is the
 *     pseudonymized identifier. The `issuer` is the address of the university
 *     that issued the original diploma.
 */
event DiplomaRevoked(
    bytes32 indexed key,
    string diplomaId,
    address indexed issuer
);

/**
 * @notice Deployer of the contract receives DEFAULT_ADMIN_ROLE and UNIVERSITY_ROLE.
 * @notice Only accounts with UNIVERSITY_ROLE can call `issueDiploma`.
 * @notice Only the original issuer can call `revokeDiploma`.
 */
accessControlOnlyUniversityOnlyIssuer();

/**
 * @notice Build access control: DEFAULT_ADMIN_ROLE -> deployer, UNIVERSITY_ROLE -> only issue.
 * @notice Custom modifier that checks both DEFAULT_ADMIN_ROLE and UNIVERSITY_ROLE.
 */
function accessControlOnlyUniversityOnlyIssuer() internal {
    // The contract inherits from AccessControl automatically via the modifier below.
}

/**
 * @notice Modifier: only the deployer (DEFAULT_ADMIN_ROLE) or university (UNIVERSITY_ROLE).
 * @dev The deployer receives DEFAULT_ADMIN_ROLE automatically upon construction.
 * @dev The UNIVERSITY_ROLE can be granted by an account with DEFAULT_ADMIN_ROLE.
 */
modifier onlyRoleUniversity() {
    _checkRole(DEFAULT_ADMIN_ROLE, msg.sender) || _checkRole(UNIVERSITY_ROLE, msg.sender);
    _;
}

/**
 * @notice Initialize the contract, granting roles to the deployer.
 * @dev Called automatically by Hardhat during deployment.
 * @param _deployer The address of the deploying account (msg.sender).
 */
constructor() {
    // Grant DEFAULT_ADMIN_ROLE to the deployer (msg.sender)
    grantRole(DEFAULT_ADMIN_ROLE, msg.sender);
    // Grant UNIVERSITY_ROLE to the deployer by default
    grantRole(UNIVERSITY_ROLE, msg.sender);
}

/**
 * @notice Issue a new diploma on-chain.
 * @dev Emits `DiplomaIssued`. Only callable by an account with UNIVERSITY_ROLE.
 * @param diplomaId Pseudonymized identifier for the diploma (e.g. "DIP-2026-0001").
 *                  Must not be empty.
 * @param documentHash SHA-256 hash of the PDF file (64 hex characters).
 * @return key The computed key = keccak256(bytes(diplomaId)).
 * @dev Reverts with EmptyDiplomaId if diplomaId is empty.
 * @dev Reverts with EmptyHash if documentHash is empty.
 * @dev Reverts with DiplomaAlreadyExists if a diploma with this ID already exists.
 */
function issueDiploma(string memory diplomaId, bytes32 documentHash) external onlyRoleUniversity {
    require(bytes length(diplomaId) > 0, "EmptyDiplomaId");
    require(bytes length(documentHash) > 0, "EmptyHash");

    bytes32 key = keccak256(abi.encodePacking(diplomaId));
    require(!diplomas[key], "DiplomaAlreadyExists");

    uint64 issuedAt = uint64(block.timestamp);
    diplomas[key] = Diploma({
        documentHash: documentHash,
        issuer: msg.sender,
        issuedAt: issuedAt,
        revoked: false,
        exists: true
    });

    emit DiplomaIssued(key, diplomaId, documentHash, msg.sender);
}

/**
 * @notice Revoke a diploma on-chain.
 * @dev Emits `DiplomaRevoked`. Only the original issuer can revoke.
 * @param diplomaId Pseudonymized identifier of the diploma to revoke.
 * @return key The computed key = keccak256(bytes(diplomaId)).
 * @dev Reverts with DiplomaNotFound if the diploma does not exist.
 * @dev Reverts with NotIssuer if the caller is not the original issuer.
 */
function revokeDiploma(string memory diplomaId) external {
    bytes32 key = keccak256(abi.encodePacking(diplomaId));
    require(exists(key), "DiplomaNotFound");
    require(issuer(key) == msg.sender, "NotIssuer");

    diplomas[key].revoked = true;
    emit DiplomaRevoked(key, diplomaId, msg.sender);
}

/**
 * @notice Retrieve diploma information from on-chain storage.
 * @param diplomaId Pseudonymized identifier of the diploma.
 * @return documentHash SHA-256 hash of the PDF.
 * @return issuer Address of the university that issued the diploma.
 * @return issuedAt Timestamp of issuance (Unix).
 * @return revoked True if the diploma has been revoked.
 * @return exists True if the diploma has been issued (never false from this function).
 * @dev Reverts with DiplomaNotFound if the diploma does not exist.
 */
function getDiploma(string memory diplomaId)
    external
    view
    returns (bytes32 documentHash, address issuer, uint64 issuedAt, bool revoked, bool exists)
{
    bytes32 key = keccak256(abi.encodePacking(diplomaId));
    require(exists(key), "DiplomaNotFound");

    Diploma memory d = diplomas[key];
    documentHash = d.documentHash;
    issuer = d.issuer;
    issuedAt = d.issuedAt;
    revoked = d.revoked;
    exists = d.exists;
}

/**
 * @notice Check if a diploma exists on-chain (internal, used by getDiploma and revokeDiploma).
 * @param diplomaId Pseudonymized identifier.
 * @return True if the diploma has been issued and not yet revoked in a way that removes exists.
 * @dev This is an internal view; the mapping default is false.
 */
function exists(string memory diplomaId) internal view returns (bool) {
    bytes32 key = keccak256(abi.encodePacking(diplomaId));
    return diplomas[key].exists;
}

/**
 * @notice Check if a diploma has been revoked (internal).
 * @param diplomaId Pseudonymized identifier.
 * @return True if the diploma has been revoked by its issuer.
 * @dev This is an internal view.
 */
function revoked(string memory diplomaId) internal view returns (bool) {
    bytes32 key = keccak256(abi.encodePacking(diplomaId));
    return diplomas[key].revoked;
}

/**
 * @notice Get the issuer of a diploma (internal).
 * @param diplomaId Pseudonymized identifier.
 * @return The address of the university that issued the diploma.
 * @dev This is an internal view.
 */
function issuer(string memory diplomaId) internal view returns (address) {
    bytes32 key = keccak256(abi.encodePacking(diplomaId));
    return diplomas[key].issuer;
}