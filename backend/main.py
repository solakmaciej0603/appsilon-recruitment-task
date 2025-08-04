# backend/main.py
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from typing import List, Optional

# --- App Initialization ---
app = FastAPI(
    title="Biodiversity API",
    description="API for visualizing species observations in Poland.",
    version="1.0.0",
)

# --- CORS Middleware ---
# This allows your React frontend (running on a different port) to communicate with this backend.
# It's a crucial security feature for web browsers.
origins = [
    "http://localhost:3000",  # The default port for React's development server
    "localhost:3000",
    # Add the URL of your deployed frontend here later
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Data Loading ---
# Load the pre-processed data for Poland into memory.
# This happens only once when the application starts.
try:
    df = pd.read_csv("occurrence_poland.csv")
    # Convert eventDate to datetime objects for time-based analysis
    df['eventDate'] = pd.to_datetime(df['eventDate'], errors='coerce')
    # Drop any rows where the date conversion failed
    df.dropna(subset=['eventDate'], inplace=True)
    # Create a combined search column for easier searching
    df['searchName'] = df['scientificName'].str.lower() + " " + df['vernacularName'].str.lower().fillna('')
except FileNotFoundError:
    print("Error: occurrence_poland.csv not found. Please run prepare_data.py first.")
    df = pd.DataFrame() # Create an empty dataframe to avoid crashing the app


# --- API Endpoints ---

@app.get("/")
def read_root():
    """A simple root endpoint to confirm the API is running."""
    return {"message": "Welcome to the Biodiversity API!"}

# Requirement: Search for species by vernacularName and scientificName.
@app.get("/api/species/search")
def search_species(query: str = Query(..., min_length=3)):
    """
    Search for species by scientific or vernacular name.
    Returns a list of unique matching names.
    A minimum of 3 characters is required for the query.
    """
    if df.empty:
        return []

    # Filter the DataFrame based on the search query
    mask = df['searchName'].str.contains(query.lower())
    results = df[mask]

    # Get unique combinations of scientific and vernacular names
    unique_species = results[['scientificName', 'vernacularName']].drop_duplicates().to_dict('records')
    
    # Limit to the top 10 results for performance
    return unique_species[:10]

# Requirement: Get observations for a selected species.
@app.get("/api/observations/{scientific_name}")
def get_observations(scientific_name: str):
    """
    Get all observations for a given scientific name.
    Returns a list of coordinates and event dates.
    """
    if df.empty:
        raise HTTPException(status_code=404, detail="Data not loaded.")

    species_data = df[df['scientificName'] == scientific_name]

    if species_data.empty:
        raise HTTPException(status_code=404, detail="Species not found.")

    # Prepare data for map visualization (GeoJSON-like structure)
    # and timeline visualization
    response_data = {
        "mapData": [
            {
                "lon": row['decimalLongitude'],
                "lat": row['decimalLatitude']
            }
            for index, row in species_data.iterrows()
        ],
        "timelineData": [
            {"date": row['eventDate']}
            for index, row in species_data.iterrows()
        ]
    }
    return response_data

# Requirement: A meaningful default view.
@app.get("/api/summary")
def get_summary_data():
    """
    Provides summary data for the default view.
    Returns the top 10 most observed species.
    """
    if df.empty:
        return {"top_species": []}
        
    # Count observations per species
    species_counts = df['scientificName'].value_counts().reset_index()
    species_counts.columns = ['scientificName', 'observationCount']
    
    # Get the top 10
    top_10_species = species_counts.head(10).to_dict('records')

    return {"top_species": top_10_species}