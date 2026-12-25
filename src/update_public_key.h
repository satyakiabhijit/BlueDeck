#pragma once
// Public keys allowed to sign releases (see update_signature.h). Written by
// scripts/new-release-key.ps1; the matching private key stays on the maintainer's PC.
// More than one key lets a new key be added before an old one is retired.
// Empty means no key is required: CI-built releases are verified via SHA256SUMS.txt and GitHub's SHA-256 asset digest over HTTPS.
namespace updates {
inline constexpr const char* ReleaseKeys[] = {
    "",
};
}
