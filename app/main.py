#API ENDPOINTS
import sqlite3

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel 

from app.db import get_db 

app = FastAPI(title="Lego Recommender")

SET_COLUMNS = "set_num, name, year, theme_name, root_theme, num_parts, img_url"

#schemas to validate incoming JSON and serialize outgoing responses 

#should match exactly to the sets table 
class LegoSet(BaseModel):
    set_num: str
    name: str
    year: int
    theme_name: str
    root_theme: str
    num_parts: int
    img_url: str

#to hold the "which do you like better" matchups 
class Pair(BaseModel):
    a: LegoSet
    b: LegoSet

#hold answer coming back and storse it 
class Vote(BaseModel):
    winner: str
    loser: str

@app.get("/pair", response_model=Pair)
def get_pair(db: sqlite3.Connection = Depends(get_db)):
    rows = db.execute(
        f"SELECT {SET_COLUMNS} FROM sets ORDER BY RANDOM() LIMIT 2"
    ).fetchall()
    if len(rows) < 2:
        raise HTTPException(500, "Not enough sets in the database")
    return {"a": dict(rows[0]), "b": dict(rows[1])}