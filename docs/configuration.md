# Profile Configuration Reference (Phase 1)

`profile-readme-builder` uses a single YAML file (such as `profile.example.yml` or a local `profile.yml`) as its source of truth. All fields are validated with Pydantic v2 after safe YAML parsing (`yaml.safe_load`). Unknown keys are rejected (`extra="forbid"`).

## Top-Level Sections

| Key | Required | Description |
| --- | --- | --- |
| `basic` | Yes | Core identity and header fields |
| `about` | No | About section heading, narrative, and custom content |
| `skills` | No | Categorized technical skills |
| `projects` | No | List of portfolio/open-source projects |
| `experience` | No | List of work/open-source roles |
| `education` | No | List of academic/formal education entries |
| `social` | No | Standard and custom social links |
| `display` | No | Theme, section visibility, ordering, GitHub stats, custom sections |

## Section Details

### `basic`

- `name` (string, required, non-empty)
- `github_username` (string, required): 1–39 characters, alphanumeric or single hyphens, no leading/trailing/consecutive hyphens.
- `professional_title` (string, optional)
- `bio` (string, optional)
- `location` (string, optional)
- `avatar_url` (HTTP/HTTPS URL, optional)
- `introduction` (string, optional)

### `about`

- `heading` (string, default `"About Me"`)
- `description` (string, optional)
- `custom_content` (string, optional)

### `skills`

All fields are optional lists of strings (automatically stripped and deduplicated):

- `programming_languages`
- `frameworks`
- `libraries`
- `tools`
- `platforms`
- `databases`
- `technologies`

### `projects` (list)

- `name` (string, required)
- `description` (string, required)
- `repository_url` (HTTP/HTTPS URL, optional)
- `demo_url` (HTTP/HTTPS URL, optional)
- `technology_tags` (list of strings, optional)
- `featured` (boolean, default `false`)

### `experience` (list)

- `role` (string, required)
- `organization` (string, required)
- `description` (string, optional)
- `start_date` (string, required)
- `end_date` (string, optional; must be omitted if `current_position` is `true`)
- `current_position` (boolean, default `false`)
- `organization_url` (HTTP/HTTPS URL, optional)

### `education` (list)

- `institution` (string, required)
- `degree` (string, required)
- `field_of_study` (string, optional)
- `start_date` (string, optional)
- `end_date` (string, optional)
- `description` (string, optional)

### `social`

- `github` (HTTP/HTTPS URL, optional)
- `linkedin` (HTTP/HTTPS URL, optional)
- `portfolio` (HTTP/HTTPS URL, optional)
- `personal_website` (HTTP/HTTPS URL, optional)
- `custom_links` (list of `{ label, url }`, optional)

### `display`

- `theme` (default `"dark-professional"`): one of `dark-professional`, `light-professional`, `terminal`, `neon`, `minimal` (human-friendly casing/spaces like `"Dark Professional"` are normalized).
- `section_visibility` (mapping of section ID → boolean): supports built-in IDs (`basic`, `about`, `skills`, `projects`, `experience`, `education`, `github_stats`, `social`) and defined custom section IDs.
- `section_ordering` (list of section IDs): ordered list without duplicates; every ID must be a built-in section or a defined custom section ID.
- `github_stats`: `enabled`, `show_stars`, `show_forks`, `show_languages`, `show_contributions`, `show_streak`, `max_languages` (`1`–`20`).
- `custom_sections` (list): `{ id, title, content, enabled, order }`. Custom `id` values must be unique lowercase slugs (`[a-z0-9][a-z0-9_-]{0,49}`) and cannot collide with built-in section names.
