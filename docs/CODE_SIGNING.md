# Code signing policy

Status: **unsigned alpha previews; trusted Authenticode signing not yet configured**.

Boncuk is built from its public GitHub source on Windows CI. Each preview includes the executable's SHA-256 and a build-info record with the source commit, workflow run and actual Authenticode status. A checksum is an integrity check, not a certificate or a guarantee of safety. Download from the project's own CI or future official releases.

Windows SmartScreen may warn about a new or unsigned application. A trusted signature helps establish publisher reputation but does not guarantee that every newly built file avoids the warning. Do not disable SmartScreen or Defender, remove download provenance, or install an untrusted root certificate to run Boncuk.

## Signing path

- Investigate SignPath Foundation free OSS signing: https://signpath.org/terms . No provider approval or certificate has been obtained. Eligibility is uncertain: new project reputation, fork rules, existing release requirement, and licensing of original and inherited art must be reviewed. Boncuk's independent Windows implementation is the proposed signing scope; do not include Yoko or upstream binaries.
- Microsoft Store MSIX is an alternative distribution route; Microsoft signs approved Store MSIX submissions. An independently distributed EXE requires its own trusted signing arrangement.
- Microsoft Artifact Signing public-trust individual eligibility is geographically limited; see https://learn.microsoft.com/azure/artifact-signing/quickstart .
- No paid certificate purchase, external account registration, or artwork relicensing without owner approval.

## Release gate

Before publishing a signed release: obtain an approved publisher identity, configure a trusted signing service with restricted credentials outside the repository, require human approval of signing requests, verify Authenticode validity and timestamp, and regenerate SHA-256 after signing. Never label an unsigned alpha as signed. No certificate private key or secret in public Git or artifacts.

Project direction and future signing approval: repository owner mkaand. ChatGPT assists development; it is not the certificate publisher. Provider-specific roles and MFA compliance must be confirmed before enrollment.

Boncuk runtime does not transmit user data; preferences remain local. See the repository README for asset rights and upstream attribution.

Microsoft reference: https://learn.microsoft.com/windows/apps/package-and-deploy/smartscreen-reputation .

## Sprint 12 mandatory acceptance (owner decision 2026-12-17)

No unsigned Windows EXE may be called the stable v1.0 release. Require a publicly trusted Authenticode signature, verified publisher, RFC 3161 timestamp, final signed-file SHA-256, and official GitHub Release provenance. Check the exact downloaded signed artifact on a normally configured Windows machine, with SmartScreen and download provenance intact. Record SmartScreen acceptance separately from signature validity; if warning persists, investigate reputation or approved Store distribution, do not claim PASS or bypass security. Store installation is an additional channel to evaluate, not a substitute for trusted signing of the standalone EXE. Provider enrollment, certificate expense and Store account registration require separate owner approval. No credentials in Git. No provider has been approved yet.

Microsoft states that OV/EV signatures do not guarantee instant reputation; Store-distributed apps avoid SmartScreen download warnings. https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation

2026-12-17: Owner submitted SignPath Foundation application; provider approval remains pending.

2026-12-18 owner direction: SignPath Foundation application rejected for insufficient public visibility; this is not a technical acceptance failure. Continue unsigned development and preview work without waiting for signing. Do not spend money or enroll in a provider without separate approval. Windows trusted Authenticode and Linux release provenance/signing remain optional investigation priorities for development; macOS Developer ID signing is not expected by the owner. Microsoft Store is not prioritized. The existing published releases stay unchanged. The final v1.0 stable signing/SmartScreen gate is to be explicitly revisited before stable publication; do not claim an unsigned binary is signed or a SmartScreen pass.
