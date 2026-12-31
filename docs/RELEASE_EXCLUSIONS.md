# Fail-closed release exclusions

The candidate `.gitignore` is a convenience only. It does not prove that a file is safe, does not remove a tracked file, and can be bypassed with force-add. Review an explicit release allowlist and scan the exact release tree before every release.

Always exclude unless individually scrubbed, reviewed, and explicitly approved:

- `.env`, credentials, API keys, private keys, provider billing material, and local credential stores.
- PowerShell/terminal logs, private runtime logs, personal chat exports, chat archives, and `harness/providers.py.bak`.
- `modal_vllm.py` and other unreviewed local launchers/configuration files until their provenance and content are approved.
- Local machine paths, usernames, environment values, and transient endpoint/session metadata.
- Unreviewed binary archives, executable artifacts, model weights, checkpoints, and generated caches.
- Private qualitative coding artifacts, coding keys, coder notes, and any person-linked material.
- Private pilot output and unapproved confirmatory results. Do not infer publication eligibility from a path or ignore rule.

Required release control: generate a candidate file inventory, compare every included path with an approved allowlist, inspect text for secrets and local paths, verify binary provenance and licensing, and stop on unknown files. Preserve the exclusion inventory and scan output with the release review; never delete existing workspace evidence to make a scan pass.