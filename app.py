from fastapi import FastAPI
from pydantic import BaseModel, Field, computed_field
from typing import Literal, Annotated
from fastapi.responses import JSONResponse
import pickle
import pandas as pd

with open('model (1).pkl', 'rb') as f:
    model = pickle.load(f)

app = FastAPI()

tier_1_cities = ["Mumbai", "Chennai", "Bengaluru", "Hyderabad", "Delhi"]
tier_2_cities = ["Jaipur", "Jaisalmer", "Patna", "Vijayawada", "Visakapatnam", "Coimbatore", "Warangal", "Asanol", "Siliguri","Jalandhar"]

class UserInput(BaseModel):
    age: Annotated[int, Field(..., gt=0, lt=60, description="Age of user")]
    weight: Annotated[float, Field(..., gt=0, description="Weight of user")]
    height: Annotated[float, Field(..., gt=0, description="Height of user")]
    income_lpa: Annotated[float, Field(..., gt=0, description="income of user")]
    smoker: Annotated[bool, Field(..., description="Is user a smoker?")]
    city: Annotated[str, Field(..., description="City that user is living in")]
    occupation: Annotated[Literal['retired', 'freelancer', 'student', 'government_job',
       'business_owner', 'unemployed', 'private_job'], Field(..., description="Occupation of user")]
    
    @computed_field
    @property
    def bmi(self) -> float:
        return self.weight/ (self.height ** 2)
    
    @computed_field
    @property
    def lifestyle_risk(self) -> str:
        if self.smoker and self.bmi > 30:
            return 'high'
        elif self.smoker or self.bmi > 27:
            return 'medium'
        else:
            return 'low'
        
    @computed_field
    @property
    def age_group(self) -> str:
        if self.age < 25:
            return "young"
        elif self.age < 45:
            return "adult"
        elif self.age < 60:
            return "middle_age"
        return "senior"
    
    @computed_field
    @property
    def city_tier(self) -> int:
        if self.city in tier_1_cities:
            return 1 
        if self.city in tier_2_cities:
            return 2 
        else:
            return 3
        
@app.post("/predict")
def predict_premium(data: UserInput):
    input_df = pd.DataFrame([{
        'bmi': data.bmi,
        'age_group': data.age_group,
        'lifestyle_risk': data.lifestyle_risk,
        'city_tier': data.city_tier,
        'income_lpa': data.income_lpa,
        'occupation': data.occupation
    }])

    prediction = str(model.predict(input_df)[0])

    return {
        "predicted_category": prediction
    }