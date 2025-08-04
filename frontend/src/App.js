// src/App.js
import React, { useState, useEffect } from 'react';
import axios from 'axios';
import MapComponent from './components/MapComponent';
import TimelineChart from './components/TimelineChart';
import './App.css';

// The base URL for our FastAPI backend
const API_URL = 'http://127.0.0.1:8000';

function App() {
  const [searchTerm, setSearchTerm] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [selectedSpecies, setSelectedSpecies] = useState(null);
  const [observationData, setObservationData] = useState({ mapData: [], timelineData: [] });
  const [isLoading, setIsLoading] = useState(false);
  const [defaultSummary, setDefaultSummary] = useState([]);
  const [isSearching, setIsSearching] = useState(false);

  // Fetch summary data for the default view
  useEffect(() => {
    axios.get(`${API_URL}/api/summary`)
      .then(response => {
        setDefaultSummary(response.data.top_species);
      })
      .catch(error => {
        console.error("Error fetching summary data:", error);
      });
  }, []);

  // Effect to fetch search results as the user types
  useEffect(() => {
    if (searchTerm.length < 3) {
      setSearchResults([]);
      return;
    }

    setIsSearching(true);
    const delayDebounceFn = setTimeout(() => {
      axios.get(`${API_URL}/api/species/search?query=${searchTerm}`)
        .then(response => {
          setSearchResults(response.data);
          setIsSearching(false);
        })
        .catch(error => {
          console.error("Error searching for species:", error);
          setIsSearching(false);
        });
    }, 500); // Debounce to avoid too many API calls

    return () => clearTimeout(delayDebounceFn);
  }, [searchTerm]);

  // Function to handle selecting a species from the search results
  const handleSelectSpecies = (species) => {
    setIsLoading(true);
    setSelectedSpecies(species);
    setSearchTerm('');
    setSearchResults([]);

    axios.get(`${API_URL}/api/observations/${species.scientificName}`)
      .then(response => {
        setObservationData(response.data);
        setIsLoading(false);
      })
      .catch(error => {
        console.error("Error fetching observation data:", error);
        setIsLoading(false);
      });
  };

  const handleSelectDefaultSpecies = (speciesName) => {
    handleSelectSpecies({ scientificName: speciesName });
  };
  
  const clearSelection = () => {
    setSelectedSpecies(null);
    setObservationData({ mapData: [], timelineData: [] });
  };


  return (
    <div className="App">
      <header className="App-header">
        <h1>Biodiversity in Poland</h1>
        <p>Visualize species observations on the map</p>
      </header>

      <main className="container">
        <div className="search-section">
          <h2>Search for a Species</h2>
          <div className="search-bar-wrapper">
            <input
              type="text"
              placeholder="Enter scientific or common name (e.g., 'Ursus arctos')"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
            {isSearching && <div className="spinner"></div>}
            {searchResults.length > 0 && (
              <ul className="search-results">
                {searchResults.map((species, idx) => (
                  <li key={idx} onClick={() => handleSelectSpecies(species)}>
                    <strong>{species.scientificName}</strong>
                    {species.vernacularName && ` (${species.vernacularName})`}
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>
        
        <div className="content-section">
          <div className="map-container">
            {selectedSpecies && (
              <div className="selection-info">
                <h3>Displaying: {selectedSpecies.scientificName}</h3>
                <button onClick={clearSelection}>Clear Selection</button>
              </div>
            )}
            {isLoading ? <p>Loading map data...</p> : <MapComponent observations={observationData.mapData} />}
          </div>
          
          <div className="details-container">
            {selectedSpecies ? (
              isLoading ? <p>Loading timeline...</p> : <TimelineChart data={observationData.timelineData} />
            ) : (
              <div className="default-view">
                <h3>Top 10 Most Observed Species</h3>
                <p>Select a species to see its observation map and timeline.</p>
                <ul>
                  {defaultSummary.map(item => (
                    <li key={item.scientificName} onClick={() => handleSelectDefaultSpecies(item.scientificName)}>
                      {item.scientificName} ({item.observationCount} observations)
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;