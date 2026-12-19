"""Tests for BasicInfo and AboutSection models."""

import pytest
from pydantic import ValidationError

from profile_readme_builder.models import AboutSection, BasicInfo


def test_basic_info_minimal_and_full() -> None:
    """BasicInfo requires name and github_username; optional fields default to None."""
    minimal = BasicInfo(name="Example Developer", github_username="example-user")
    assert minimal.name == "Example Developer"
    assert minimal.github_username == "example-user"
    assert minimal.professional_title is None
    assert minimal.avatar_url is None

    full = BasicInfo(
        name="  Example Developer  ",
        github_username="example-user",
        professional_title="Backend Engineer",
        bio="Building open-source developer tools.",
        location="Remote",
        avatar_url="https://avatars.githubusercontent.com/u/1?v=4",
        introduction="Welcome to my GitHub profile.",
    )
    assert full.professional_title == "Backend Engineer"
    assert full.avatar_url == "https://avatars.githubusercontent.com/u/1?v=4"


def test_basic_info_rejects_empty_name_or_bad_avatar() -> None:
    """Empty name or unsafe avatar URL fails validation."""
    with pytest.raises(ValidationError):
        BasicInfo(name="   ", github_username="example-user")

    with pytest.raises(ValidationError):
        BasicInfo(
            name="Example Developer",
            github_username="example-user",
            avatar_url="javascript:alert(1)",
        )


def test_about_section_defaults_and_custom_content() -> None:
    """AboutSection defaults heading to 'About Me' and supports custom content."""
    default_about = AboutSection()
    assert default_about.heading == "About Me"
    assert default_about.description is None
    assert default_about.custom_content is None

    custom_about = AboutSection(
        heading="Who I Am",
        description="I build reliable CLI and web tools.",
        custom_content="Currently exploring distributed systems.",
    )
    assert custom_about.heading == "Who I Am"
    assert custom_about.custom_content == "Currently exploring distributed systems."
