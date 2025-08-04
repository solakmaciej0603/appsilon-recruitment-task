# backend/tests/test_main.py
from fastapi.testclient import TestClient
from backend.main import app # Use relative import to get the app from the parent directory

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the Biodiversity API!"}

def test_search_species_success():
    # This test assumes 'Speyeria' will be in the test data
    response = client.get("/api/species/search?query=Speyeria")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # Check if at least one result contains 'Speyeria aglaja'
    assert any("Speyeria aglaja" in s['scientificName'] for s in data)

def test_search_species_min_length():
    response = client.get("/api/species/search?query=bi")
    assert response.status_code == 422 # Unprocessable Entity for failed validation
    
def test_get_observations_success():
    # This test assumes 'Speyeria aglaja' is a valid species name in the data
    response = client.get("/api/observations/Speyeria aglaja")
    assert response.status_code == 200
    data = response.json()
    assert "mapData" in data
    assert "timelineData" in data
    assert isinstance(data["mapData"], list)
    assert isinstance(data["timelineData"], list)
    # If there's map data, check its structure
    if data["mapData"]:
        assert "lon" in data["mapData"][0]
        assert "lat" in data["mapData"][0]

def test_get_observations_not_found():
    response = client.get("/api/observations/NonExistentSpecies 123")
    assert response.status_code == 404
    assert response.json() == {"detail": "Species not found."}

def test_get_summary_data():
    response = client.get("/api/summary")
    assert response.status_code == 200
    data = response.json()
    assert "top_species" in data
    assert isinstance(data["top_species"], list)
    assert len(data["top_species"]) <= 10
    if data["top_species"]:
        assert "scientificName" in data["top_species"][0]
        assert "observationCount" in data["top_species"][0]