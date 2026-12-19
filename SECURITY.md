# Security Policy

## Supported Versions

The latest `main` and `develop` branches are supported.

## Security Design

- **Safe YAML Parsing:** Uses `yaml.safe_load` only; never executes arbitrary Python objects.
- **No Secret Storage:** Never store GitHub tokens in `profile.yml`. Optional `GITHUB_TOKEN` / `GH_TOKEN` is read from environment variables and redacted from errors.
- **Workspace Confinement:** The Local Preview Studio binds to `127.0.0.1` by default and restricts file operations to the configured workspace.
- **Injection Protection:** SVG text is XML-escaped and unsafe HTML tags (`<script>`, `<iframe>`, etc.) are stripped from Markdown.

## Reporting a Vulnerability

Please report security issues privately to the repository maintainer via GitHub Security Advisories rather than opening a public issue.
