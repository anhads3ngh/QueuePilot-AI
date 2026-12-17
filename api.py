from fastapi import FastAPI
from pydantic import BaseModel, Field
from model import route, clean
from fastapi import HTTPException

app=FastAPI(title='QueuePilot')

class Ticket(BaseModel):
    text: str = Field(min_length=1,max_length=500)
    threshold: float = Field(default=.5,ge=.30,le=.95)

@app.post('/route')
def classify(ticket:Ticket):
    if not clean(ticket.text):
        raise HTTPException(422,'Provide a short English ticket description')
    return route(ticket.text,ticket.threshold)
