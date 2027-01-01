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

@app.post("/vote", status_code=201)
def vote(v: Vote, db: sqlite3.Connection = Depends(get_db)):
    if v.winner == v.loser:
        raise HTTPException(400, "Winner and loser must be different sets")

    found = db.execute(
        "SELECT COUNT(*) FROM sets WHERE set_num IN (?, ?)", (v.winner, v.loser)
    ).fetchone()[0]
    if found != 2:
        raise HTTPException(404, "Unknown set number")

    cur = db.execute(
        "INSERT INTO comparisons (winner, loser) VALUES (?, ?)", (v.winner, v.loser)
    )
    db.commit()
    return {"id": cur.lastrowid, "total_votes": count_votes(db)}

@app.get("/stats")
def stats(db: sqlite3.Connection = Depends(get_db)):
    return {"total_votes": count_votes(db)}


def count_votes(db: sqlite3.Connection) -> int:
    return db.execute("SELECT COUNT(*) FROM comparisons").fetchone()[0]

#if no api route matched, serve a file
from pathlib import Path
from fastapi.staticfiles import StaticFiles

STATIC_DIR = Path(__file__).resolve().parent / "static"


#ELO endpoint 

from app.data import load_sets, load_votes
from app.elo import elo_ratings


@app.get("/leaderboard")
def leaderboard(limit: int = 20, db: sqlite3.Connection = Depends(get_db)):
    sets, votes = load_sets(db), load_votes(db)
    ratings = elo_ratings(votes).sort_values(["rating", "games"], ascending=False)
    top = ratings.head(limit).join(sets)
    return top.reset_index(names="set_num").to_dict("records")




app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")