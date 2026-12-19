"""Module entrypoint for validating a profile YAML file in Phase 1."""

import sys
from pathlib import Path

from profile_readme_builder.exceptions import ProfileConfigError
from profile_readme_builder.loader import load_profile


def main(argv: list[str] | None = None) -> int:
    """Validate a profile YAML file and print a concise summary."""
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("Usage: python -m profile_readme_builder <path-to-profile.yml>", file=sys.stderr)
        return 2

    target = Path(args[0])
    try:
        profile = load_profile(target)
    except ProfileConfigError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    print(
        f"Valid profile configuration '{target}' "
        f"(user={profile.basic.github_username}, theme={profile.display.theme.value})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
