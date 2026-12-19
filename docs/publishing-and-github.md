# Publishing, GitHub Integration & Actions Guide (Phase 4)

## 1. Publishing Your Generated Profile to GitHub

1. **Fork** this repository on GitHub and clone your fork.
2. **Initialize & edit** your local `profile.yml`:
   ```bash
   profileforge init
   ```
3. **Validate** your configuration:
   ```bash
   profileforge validate --config profile.yml
   ```
4. **Generate** `README.md` and SVG assets:
   ```bash
   profileforge generate --config profile.yml --output-dir output
   ```
   Or export a ZIP archive with `profileforge export`.
5. **Create your GitHub profile repository**:
   - On GitHub, create a new public repository named **exactly** after your GitHub username (e.g., `octocat/octocat`).
6. **Publish** `output/README.md` and `output/assets/*.svg` to the root of that repository, then commit and push.

## 2. Optional GitHub API Integration

- Basic README generation works **without** any GitHub token.
- To avoid unauthenticated API rate limits when fetching public stats, set `GITHUB_TOKEN` (or `GH_TOKEN`) in your environment:
  ```bash
  export GITHUB_TOKEN="your_public_read_only_token"
  ```
- **Never** put tokens in `profile.yml` or commit them to Git.

## 3. Optional GitHub Actions Automation

Two optional workflows are included in `.github/workflows/`:
- `generate-manual.yml`: Trigger manually via **Actions → Manual Profile README Generation → Run workflow**.
- `generate-scheduled.yml`: Runs weekly (`0 6 * * 1`) and commits only when generated files change.

To use them in your fork, enable GitHub Actions in your fork's **Settings → Actions** and ensure `profile.yml` is present.
