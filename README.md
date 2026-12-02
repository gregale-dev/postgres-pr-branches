# Rehearse pull requests on separate PostgreSQL branches

This synthetic, bearer-protected sample runs on ordinary disposable Gregale apps.
It does not alter or attach credentials to a built-in GitHub PR preview.

See [the guide](https://gregale.dev/docs/postgres-branch-per-pr) for setup.
The release command needs a migration-role binding; runtime needs only read/write.
Run the isolation test with the source app and the two review app URLs:

```sh
# Export GREGALE_SMOKE_TOKEN securely, then run:
python3 smoke.py "https://SOURCE.gregale.app" "https://FIRST.gregale.app" "https://SECOND.gregale.app"
```

Use only the disposable apps and synthetic data. Keep request authentication on.
