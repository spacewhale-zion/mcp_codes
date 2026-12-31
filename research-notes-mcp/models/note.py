from datetime import datetime
from pydantic import BaseModel, Field, field_validator


def clean_text(value: str) -> str:
    value = value.strip()

    if not value:
        raise ValueError(
            "Field cannot be empty or whitespace"
        )

    return value


def clean_tags(tags: list[str]) -> list[str]:
    unique_tags = []

    for tag in tags:
        tag = tag.strip()

        if not tag:
            raise ValueError(
                "Tags cannot be empty or whitespace"
            )

        if tag not in unique_tags:
            unique_tags.append(tag)

    return unique_tags


class NoteCreate(BaseModel):
    
    title:str = Field(min_length=1,max_length=200,description="Title of the note")
    content:str = Field(min_length=1,max_length=200000,description="Content of the note")
    tags:list[str]=Field(default_factory=list,description="List of tags associated with the note")
    
    @field_validator("title","content",mode="before")
    @classmethod
    def validate_text(cls,value:str):
        if isinstance(value,str):
            return clean_text(value)
        
        return value
            
        
    
    @field_validator("tags",mode="after")
    @classmethod
    def validate_tags(cls, tags: list[str]) -> list[str]:
        
        return clean_tags(tags)
    

class NoteUpdate(BaseModel):
    title:str | None = Field(default=None, min_length=1, max_length=200, description="Title of the note")
    content:str | None = Field(default=None, min_length=1, max_length=200000, description="Content of the note")
    tags:list[str] | None = Field(default=None, max_length=10, description="List of tags associated with the note")
    
    @field_validator("title","content",mode="before")
    @classmethod
    def validate_text(cls,value:str):
        
            if value is None:
                return None
            
            if isinstance(value,str):
                return clean_text(value)
            
            return value
            
            
        
    @field_validator("tags",mode="after")
    @classmethod
    def validate_tags(cls, tags: list[str]) -> list[str]:
        
            if tags is None:
                return None
            return clean_tags(tags)
        
        
class Note(BaseModel):
    id:int=Field(gt=0,description="Unique identifier for the note")
    title:str
    content:str
    tags:list[str]
    created_at:datetime
    updated_at:datetime
    