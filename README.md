# Biodiversity Visualization App

This web application visualizes biodiversity observation data from Poland. Users can search for species and see their observed locations on a map, along with a timeline of when those observations were made.

This project was built as part of the recruitment process for Appsilon.

## Features

*   **Species Search:** Search for species by their scientific or vernacular (common) names.
*   **Interactive Map:** View geolocated observations for a selected species on an interactive map.
*   **Observation Timeline:** See a chart showing the number of observations per year for the selected species.
*   **Default Summary View:** The initial view displays the top 10 most frequently observed species in the dataset.

## Tech Stack

*   **Backend:** Python with **FastAPI**. Chosen for its high performance, ease of use, and automatic OpenAPI documentation.
*   **Frontend:** **React**. A powerful JavaScript library for building user interfaces.
*   **Data Processing:** **Pandas** for efficient data manipulation and filtering.
*   **Mapping Library:** **Leaflet** with `react-leaflet` for React integration.
*   **Charting Library:** **Recharts** for creating the timeline visualization.
*   **Deployment:** The application is deployed on **Render**.

### [Optional] Extra Features Implemented

*   **Beautiful UI:** I used a clean, component-based CSS approach to create a user-friendly and visually appealing interface. The layout is responsive and adapts to different screen sizes. I chose this approach for its simplicity and maintainability without adding heavy UI framework dependencies for this specific project scope.
*   **Performance Optimization:**
    1.  **Data Pre-processing:** The initial large dataset is filtered down to only Poland-based observations in a one-time script (`prepare_data.py`). This dramatically reduces the amount of data the live application needs to handle, resulting in a very fast startup time.
    2.  **Debounced Search:** The frontend search input is "debounced," meaning it waits 500ms after the user stops typing before sending a request to the backend. This prevents spamming the API with a request for every single keystroke.
*   **Infrastructure Skill:** The application is fully deployed and accessible online via Render.

## Project Structure

```
.
├── backend/            # FastAPI application
│   ├── tests/          # Pytest unit tests
│   ├── venv/           # Virtual environment
│   ├── check_file.py   # Script to get original file header
│   ├── main.py         # Main API logic
│   ├── prepare_data.py # Script to filter data
│   └── occurrence_poland.csv # Filtered dataset
└── frontend/           # React application
    ├── public/
    └── src/
        ├── components/ # Reusable React components
        ├── App.js      # Main application component
        └── ...
```

## Setup and Local Development

### Prerequisites

*   Python 3.8+
*   Node.js 16+
*   Git

### Instructions

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd appsilon-recruitment-task
    ```

2.  **Backend Setup:**
    ```bash
    cd backend
    python -m venv venv
    # On Windows: venv\Scripts\activate
    # On Mac/Linux: source venv/bin/activate
    pip install -r requirements.txt
    
    # IMPORTANT: Run the data preparation script first
    python prepare_data.py
    
    # Run the backend server
    uvicorn main:app --reload
    ```
    The backend will be available at `http://127.0.0.1:8000`.

3.  **Frontend Setup:**
    (In a new terminal)
    ```bash
    cd frontend
    npm install
    npm start
    ```
    The frontend will be available at `http://localhost:3000`.

## API Endpoints

The backend provides the following endpoints (documented via Swagger UI at `http://127.0.0.1:8000/docs`):

*   `GET /api/summary`: Get summary data for the default view.
*   `GET /api/species/search?query={query}`: Search for species.
*   `GET /api/observations/{scientific_name}`: Get all observations for a species.