"""Root ProfileConfig Pydantic model."""

from pydantic import Field

from profile_readme_builder.models.base import ProfileBaseModel
from profile_readme_builder.models.basic import AboutSection, BasicInfo
from profile_readme_builder.models.career import EducationItem, ExperienceItem
from profile_readme_builder.models.display import CustomSection, DisplaySettings, SocialLinks
from profile_readme_builder.models.portfolio import ProjectItem, SkillsConfig


class ProfileConfig(ProfileBaseModel):
    """Complete single-source-of-truth profile configuration."""

    basic: BasicInfo = Field(..., description="Core identity and header information.")
    about: AboutSection = Field(default_factory=AboutSection, description="About section.")
    skills: SkillsConfig = Field(default_factory=SkillsConfig, description="Technical skills.")
    projects: list[ProjectItem] = Field(
        default_factory=list, description="Portfolio and open-source projects."
    )
    experience: list[ExperienceItem] = Field(
        default_factory=list, description="Work and open-source experience."
    )
    education: list[EducationItem] = Field(
        default_factory=list, description="Academic and formal education."
    )
    social: SocialLinks = Field(default_factory=SocialLinks, description="Social links.")
    display: DisplaySettings = Field(
        default_factory=DisplaySettings,
        description="Theme, section visibility, ordering, and custom sections.",
    )

    def get_custom_section(self, section_id: str) -> CustomSection | None:
        """Return a custom section by ID, or None if not found."""
        for section in self.display.custom_sections:
            if section.id == section_id:
                return section
        return None

    def visible_sections(self) -> list[str]:
        """Return ordered list of visible section IDs."""
        return self.display.resolved_section_order()

    def featured_projects(self) -> list[ProjectItem]:
        """Return projects marked as featured."""
        return [project for project in self.projects if project.featured]
