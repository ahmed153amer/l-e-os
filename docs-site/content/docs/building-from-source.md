---
title: Building from Source
weight: 6
---

You can rebuild L-E-OS either **automatically on GitHub Actions** (recommended — no local Linux host required) or **locally on Debian 13 (`trixie`)**.

## Option 1 — GitHub Actions (Automated CI & Releases)

The repository includes `.github/workflows/build-iso.yml`:

- **Push a version tag (`v*`)** to build both **`full`** and **`lean`** hybrid ISOs in parallel and automatically publish a GitHub Release marked **Latest** with `.iso` and `.sha256` assets:

```bash
git tag v1.1
git push origin v1.1
```

- **Manual run (`workflow_dispatch`):** go to **Actions → Build L-E-OS ISO (Debian 13 live-build) → Run workflow**, choose `profile` (`both`, `full`, or `lean`), optional `installer`, `remove_adwaita`, and optional `release_tag`.

{{< callout type="info" >}}
  Enable **Settings → Actions → General → Workflow permissions → Read and write permissions** so the release job can create GitHub Releases.
{{< /callout >}}

## Option 2 — Local Build on Debian 13 (`trixie`)

Install dependencies:

```bash
sudo apt update
sudo apt install --no-install-recommends \
  live-build debootstrap squashfs-tools xorriso \
  grub-efi-amd64-bin grub-pc-bin mtools dosfstools \
  syslinux-common isolinux ca-certificates git python3 bash coreutils
```

Run `build.sh`:

```bash
# Full profile (Firefox ESR + Chromium)
sudo ./build.sh --profile full

# Lean profile (Firefox ESR only)
sudo ./build.sh --profile lean

# Useful flags
./build.sh --assets-only          # Regenerate wallpapers, splashes, brand sheet & slides (no sudo)
sudo ./build.sh --skip-assets     # Reuse pre-built assets (used in CI)
sudo ./build.sh --installer       # Also include Debian text installer
sudo ./build.sh --remove-adwaita  # Remove minimal Adwaita/symbolic fallback completely
```

## Static Verification Suite

Before pushing changes, validate shell syntax, image dimensions, YAML files, and Plymouth script references without root:

```bash
python3 scripts/verify_tree.py
```

## Deploying This Docs Site & Homepage

`.github/workflows/deploy-docs.yml` builds this Hextra documentation site into `/guide/` and merges it with `docs/` at the root of GitHub Pages:

- Homepage: `https://ahmed153amer.github.io/l-e-os/`
- Hextra Docs: `https://ahmed153amer.github.io/l-e-os/guide/`

In **Settings → Pages → Build and deployment**, set **Source** to **GitHub Actions**.
