from typing import List, Optional
from pydantic import BaseModel, Field, model_validator, ValidationInfo
from datetime import datetime

def parse_date_string(date_str: str) -> datetime:
    """Helper to parse generic date strings like '2020-01' or 'Present'."""
    if not date_str or date_str.lower() == "present":
        return datetime.now()
    
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        pass
    
    try:
        return datetime.strptime(date_str, "%Y-%m")
    except ValueError:
        pass

    try:
        return datetime.strptime(date_str, "%Y")
    except ValueError:
        return datetime.min 
    
class PersonalInfo(BaseModel):
    full_name: str = Field(..., description="The candidate's full legal name.")
    email: Optional[str] = Field(None, description="Email address.")
    phone: Optional[str] = Field(None, description="Phone number.")
    linkedin_url: Optional[str] = Field(None, description="LinkedIn profile URL.")
    location: Optional[str] = Field(None, description="City and State/Country.")

class EducationItem(BaseModel):
    institution: str = Field(..., description="University or School name.")
    degree: str = Field(..., description="Degree obtained (e.g., B.S. Computer Science).")
    start_date: Optional[str] = Field(None, description="Start date in YYYY-MM format.")
    end_date: Optional[str] = Field(None, description="End date in YYYY-MM format. Use 'Present' if currently enrolled.")
    
    @model_validator(mode='after')
    def check_dates(self):
        """Validates that the end date is not before the start date."""
        if self.start_date and self.end_date:
            start = parse_date_string(self.start_date)
            end = parse_date_string(self.end_date)
            
            # We ignore the check if strictly 'datetime.min' (parsing failed)
            if start != datetime.min and end != datetime.min:
                if end < start:
                    raise ValueError(f"Education End Date ({self.end_date}) cannot be before Start Date ({self.start_date})")
        return self

class WorkExperienceItem(BaseModel):
    company: str = Field(..., description="Name of the company.")
    role: str = Field(..., description="Job title.")
    start_date: str = Field(..., description="Start date in YYYY-MM format.")
    end_date: Optional[str] = Field(None, description="End date in YYYY-MM format. Use 'Present' if currently employed.")
    description: Optional[str] = Field(None, description="Brief summary of responsibilities.")
    achievements: List[str] = Field(
        ..., 
        description="A list of specific, quantified achievements (e.g., 'Increased revenue by 20%'). Do not just list duties."
    )

    @model_validator(mode='after')
    def check_dates_and_content(self):
        # 1. Date Validation
        if self.start_date and self.end_date:
            start = parse_date_string(self.start_date)
            end = parse_date_string(self.end_date)
            
            if start != datetime.min and end != datetime.min:
                if end < start:
                    raise ValueError(f"Work Experience End Date ({self.end_date}) cannot be before Start Date ({self.start_date}) for {self.company}")

        # 2. Achievement Validation (Enforcing "Quantified" requirement)
        # This is strict! It will force GPT to retry if it returns empty achievements.
        if not self.achievements:
            raise ValueError(f"Work experience at {self.company} must have at least one achievement listed.")
            
        return self

class SkillCategory(BaseModel):
    category_name: str = Field(..., description="Name of the skill category (e.g., 'Programming Languages', 'Soft Skills').")
    skills: List[str] = Field(..., description="List of skills in this category.")

# --- Top Level Model ---

class Resume(BaseModel):
    personal_info: PersonalInfo
    summary: Optional[str] = Field(None, description="A brief professional summary or objective statement.")
    education: List[EducationItem] = Field(default_factory=list)
    work_experience: List[WorkExperienceItem] = Field(default_factory=list)
    skills: List[SkillCategory] = Field(default_factory=list, description="Skills grouped by category.")