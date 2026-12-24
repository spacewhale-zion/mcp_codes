from pydantic import BaseModel,Field,ValidationError,ConfigDict
import json
class Student(BaseModel):
    model_config = ConfigDict(extra="forbid",strict=True)
    name:str = Field(min_length=2,max_length=50,description="The name of the student")
    age:int = Field(ge=0,le=120,description="The age of the student")
    cgpa:float = Field(ge=0.0,le=10.0,description="The CGPA of the student")
    
try:
    
    data = {
    "name": "Aryan",
    "age": "32",
    "cgpa": 9.0
    }
    student=Student(**data)
    Student.model_validate(data)
    print(student.model_dump())
    print(student.model_dump_json())
    print(
        json.dumps(
            Student.model_json_schema(), indent=4
        )
    )


except ValidationError as e:
    print(e)
