from pydantic import BaseModel, Field, EmailStr, HttpUrl

class Evidence(BaseModel):
    kind: str = Field(min_length=2, max_length=40)
    label: str = Field(min_length=2, max_length=200)
    url: HttpUrl | None = None

class Achievement(BaseModel):
    id: str = Field(min_length=1, max_length=80)
    text: str = Field(min_length=8, max_length=800)
    skills: list[str] = Field(default_factory=list, max_length=30)
    evidence: list[Evidence] = Field(default_factory=list, max_length=20)

class Experience(BaseModel):
    role: str = Field(min_length=1, max_length=120)
    organization: str = Field(min_length=1, max_length=120)
    start: str = Field(min_length=4, max_length=20)
    end: str | None = Field(default=None, max_length=20)

class Education(BaseModel):
    institution: str = Field(min_length=1, max_length=120)
    credential: str = Field(min_length=1, max_length=120)

class Profile(BaseModel):
    id: str = Field(min_length=1, max_length=80, pattern=r"^[A-Za-z0-9_-]+$")
    full_name: str = Field(min_length=2, max_length=120)
    headline: str = Field(min_length=2, max_length=180)
    email: str = Field(min_length=3, max_length=254)
    location: str = Field(default="", max_length=120)
    skills: list[str] = Field(default_factory=list, max_length=100)
    experience: list[Experience] = Field(default_factory=list, max_length=50)
    achievements: list[Achievement] = Field(default_factory=list, max_length=200)
    education: list[Education] = Field(default_factory=list, max_length=50)

class Requirement(BaseModel):
    label: str = Field(min_length=2, max_length=240)
    skills: list[str] = Field(default_factory=list, max_length=30)

class RoleBrief(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    requirements: list[Requirement] = Field(min_length=1, max_length=100)
