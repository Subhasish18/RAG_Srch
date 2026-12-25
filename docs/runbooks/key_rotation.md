# Runbook: API Key Rotation (Incident Response)

If `.env` or any API key is accidentally committed or pasted into logs:

1. **Revoke the leaked key immediately** in the Google AI Studio / Groq console.
2. Generate a replacement key and update only your local `.env` or deployment secret store.
3. Verify `.env` is ignored (`git check-ignore -v .env`).
4. Scrub the secret from Git history before pushing further (`git filter-repo` or BFG) and force-push if authorized.
5. Run `gitleaks` locally or trigger `.github/workflows/security-scan.yml` to verify clean state.
