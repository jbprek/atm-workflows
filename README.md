# atm-workflows

Reusable GitHub Actions workflows for the ATM banking simulation's repositories. Callers pin a major tag (`@v1`);
move the tag after a compatible change, and make `v2` for a breaking one.

| Workflow | For | Does |
|---|---|---|
| `maven-service.yml` | `atm-bank-service`, `atm-proxy-service`, `atm-simulator` | `./mvnw verify` with `-Drevision` from the tag. On main and tags: image to GHCR (`main`, `sha-…`; on tags `1.2.3`, `latest`). On tags: GitHub Release with `target/<repo>.jar`, and with `publish-package: true` the Maven package. Then `repository_dispatch` to `atm-system` |
| `node-web.yml` | `atm-web` | `npm ci`, `npm test`, `npm run build`, the browser tests against `atm-system`'s Compose file with this commit's image, then image, release and dispatch as above |
| `wiki-sync.yml` | every repository | `docs/*.md` and the home file to the repository's wiki, links rewritten |

## Use

```yaml
# .github/workflows/ci.yml in atm-bank-service
on:
  push: { branches: [main], tags: ['v*'] }
  pull_request:
permissions: {}
jobs:
  ci:
    uses: jbprek/atm-workflows/.github/workflows/maven-service.yml@v1
    permissions: { contents: write, packages: write }
    secrets: { dispatch-token: '${{ secrets.SYSTEM_DISPATCH_TOKEN }}' }
```

Releasing a module: `git tag v1.2.0 && git push origin v1.2.0`.

## Settings the callers need

- **`SYSTEM_DISPATCH_TOKEN`** (optional), in each module repository: a fine-grained token with *Contents: read and
  write* on `atm-system` only. Without it, the system test still runs every night.
- **Package access:** after the first image is pushed, open each package's settings, then *Manage Actions access*.
  Give `atm-system` read access to all four images, and `atm-web` read access to the two services' images.
- **Wiki:** save the first page of each repository's wiki once in the web interface.
- **`atm-system`:** under *Actions → General*, allow GitHub Actions to create pull requests, for the `versions.env`
  updates.
