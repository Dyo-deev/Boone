---
name: ipa-sign-install
description: Inspect an unsigned/signed IPA and guide safe signing + installation from a phone, with the user's own certificate. Use when a user has an .ipa and asks how to install it, whether it is signed, or why install failed.
---

# IPA sign & install (phone-first)

Most IPA guides assume a Mac and Xcode. This skill is for phone-first users.

## Steps
1. Inspect first, never guess: `python3 tools/ipa_inspect.py <file>.ipa --json`
   Report bundle id, version, minimum iOS, signed or not, provisioning profile, SHA-256.
2. If unsigned: it must be signed with the **user's own** Apple ID/certificate
   (AltStore, SideStore, ESign, or their signing service). Never ask for their
   certificate private key, Apple ID password, or OTP in chat.
3. If signed but no provisioning profile: warn it likely will not install;
   re-signing with their own certificate is the fix.
4. Check minimum iOS against the user's iOS version before they try.
5. Verify the SHA-256 matches the file they received; a mismatch means re-download.
6. Free Apple ID signing expires in 7 days; paid developer certificate 1 year.
   Say which applies. SideStore/AltStore refresh over Wi-Fi/VPN as documented there.

## Never
- Never use someone else's certificate, shared signing services of unknown origin,
  or bypass activation/iCloud locks.
- Never modify a sealed IPA you were told not to inspect.
