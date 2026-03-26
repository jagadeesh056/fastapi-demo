from fastapi import FastAPI, HTTPException, Path, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional
import json

app = FastAPI()

class Patients(BaseModel):
    id: Annotated[str, Field(..., description="id of patient", title="Patient ID", examples=["P01, P02"])]
    name: Annotated[str, Field(..., description="name of patient", title="Patient Name", examples=["Akilesh", "Birender"])]
    city: Annotated[str, Field(..., description="City of Pateint", title="Patient's City Name", examples=["Hyd", "Rjy"])]
    age: Annotated[int, Field(..., gt=0, lt=60, description="Age of patient")]
    gender: Annotated[Literal['male', 'female', 'other'], Field(..., description="gender of Patient")]
    height: Annotated[float, Field(gt=0, description="Height of patient in mts")]
    weight: Annotated[float, Field(gt=0, description="Height of Patient in kgs")]

    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight/(self.height ** 2),2) 

    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif self.bmi < 30:
            return "Normal"
        return "Obese"
    
class updatePatient(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0)]
    gender: Annotated[Optional[Literal['male', 'female']], Field(default= None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]

def loaddata():
    with open('patients.json', 'r') as f:
        data = json.load(f)
    return data

def savedata(data):
    with open('patients.json', 'w') as f:
        json.dump(data, f)

patients_data = loaddata()

@app.get("/")
def home():
    return {"message": "Welcome to Webpage"}

@app.get("/view")
def view_patients():
    return patients_data

@app.get('/viewpatient/{patient_id}')
def view_patient(patient_id: str = Path(..., description="Patient ID is required")):
    if patient_id in patients_data:
        return patients_data[patient_id]
    raise HTTPException(status_code=404, detail="No patient ID found")

@app.get('/sort')
def sortPatients(sort_by: str = Query(..., description = "Sort on basis on height, weight, bmi"), order: str = Query(..., description="asc or dsc of sort by fields")):
    valid_fields = ["height", "weight", "bmi"]
    if sort_by not in valid_fields:
        raise HTTPException(status_code=409, detail="Give height/weight/bmi")
    
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=404, detail="Give asc or dsc")
    
    sort_order = True if order == 'desc' else False
    
    sorted_data = sorted(patients_data.values(), key = lambda x: x.get(sort_by, 0), reverse=sort_order)
    return sorted_data

@app.post("/create")
def new_patient(patient: Patients):
    if patient.id in patients_data:
        raise HTTPException(status_code=409, detail="Patient ID already exists")

    patients_data[patient.id] = patient.model_dump(exclude=['id'])

    savedata(patients_data)

    return JSONResponse(
        status_code=201,
        content={"message": "New patient ID created"}
    )

    
@app.put('/edit/{patient_id}')
def update_patient(patient_id: str, update_patient: updatePatient):
    if patient_id not in patients_data:
        raise HTTPException(status_code=404, detail={"message": "Patient ID not found for updating"})
    
    existing_patient_info = patients_data[patient_id]

    updated_patient_info = update_patient.model_dump(exclude_unset=True)

    for key, value in updated_patient_info.items():
        existing_patient_info[key] = value 

    patients_data[patient_id] = existing_patient_info 

    # existing patient -> pydantic object -> updated bmi + verdict
    existing_patient_info['id'] = patient_id
    patients_pydantic_obj = Patients(**existing_patient_info)
    existing_patient_info = patients_pydantic_obj.model_dump(exclude="id")

    # pydantic_obj -> Dict 
    patients_data[patient_id] = existing_patient_info

    #save data
    savedata(patients_data)

    return JSONResponse(status_code=201, content={"message": "Patient is updated"})

@app.delete('/delete/{patient_id}')
def delete_patient(patient_id: str):
    if patient_id not in patients_data:
        raise HTTPException(status_code=404, detail={"message": "Patient Not found"})
    
    del patients_data[patient_id]
    savedata(patients_data)

    return JSONResponse(status_code=200, content={"message": "Patient is deleted"})
