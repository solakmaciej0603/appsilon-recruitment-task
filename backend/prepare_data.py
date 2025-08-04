# backend/prepare_data.py
import pandas as pd
import os

print("Starting data preparation...")

# Define file paths
input_file_path = 'occurrence.csv' 
output_csv_path = 'occurrence_poland.csv'

# --- THE KEY FIX IS HERE ---
# Use the EXACT column names you discovered from check_file.py
# We only need these specific columns for our application.
columns_to_read = [
    'scientificName',
    'vernacularName',
    'longitudeDecimal', # Corrected name
    'latitudeDecimal',  # Corrected name
    'eventDate'
]

# These are the names we WANT in our final, clean file.
# We will rename the columns after reading them.
final_column_names = {
    'scientificName': 'scientificName',
    'vernacularName': 'vernacularName',
    'longitudeDecimal': 'decimalLongitude', # We rename this
    'latitudeDecimal': 'decimalLatitude',   # We rename this
    'eventDate': 'eventDate'
}


if not os.path.exists(input_file_path):
    print(f"Error: Input file not found at '{input_file_path}'")
    print("Please place 'occurrence.csv' in the 'backend' directory.")
else:
    print(f"Reading large CSV file: {input_file_path}. This may take a few minutes.")
    
    try:
        chunk_size = 100000
        poland_data_chunks = []

        # Use sep=',' and the correct list of columns to read ('columns_to_read')
        with pd.read_csv(input_file_path, sep=',', chunksize=chunk_size, on_bad_lines='warn', usecols=columns_to_read, low_memory=False) as reader:
            for i, chunk in enumerate(reader):
                print(f"Processing chunk {i+1}...")
                
                # Drop rows where essential data is missing
                chunk.dropna(subset=['scientificName', 'longitudeDecimal', 'latitudeDecimal', 'eventDate'], inplace=True)
                
                # Rename the columns to match what the rest of our application expects
                chunk.rename(columns=final_column_names, inplace=True)

                # Filter by a geographical bounding box for Poland.
                # Use the new, renamed columns for filtering.
                poland_chunk = chunk[
                    (chunk['decimalLatitude'] >= 49) & (chunk['decimalLatitude'] <= 55) &
                    (chunk['decimalLongitude'] >= 14) & (chunk['decimalLongitude'] <= 24)
                ]
                if not poland_chunk.empty:
                    poland_data_chunks.append(poland_chunk)

        if not poland_data_chunks:
            print("No data for Poland was found in the file.")
        else:
            print("Concatenating filtered data...")
            df_poland = pd.concat(poland_data_chunks, ignore_index=True)

            print(f"Found {len(df_poland)} observations in Poland.")
            
            # --- CREATE YEAR, MONTH, DAY COLUMNS ---
            print("Parsing dates and creating year, month, day columns...")
            # Convert 'eventDate' to datetime objects. 'coerce' will turn failures into NaT (Not a Time).
            df_poland['eventDate'] = pd.to_datetime(df_poland['eventDate'], errors='coerce')
            # Drop any rows that failed date conversion
            df_poland.dropna(subset=['eventDate'], inplace=True)
            # Create the missing year, month, day columns
            df_poland['year'] = df_poland['eventDate'].dt.year
            df_poland['month'] = df_poland['eventDate'].dt.month
            df_poland['day'] = df_poland['eventDate'].dt.day
            # Convert year to integer to avoid '.0' in the output
            df_poland['year'] = df_poland['year'].astype(int)

            print(f"Saving filtered and processed data to {output_csv_path}...")
            
            # Save the final, clean DataFrame to our output file.
            df_poland.to_csv(output_csv_path, index=False)
            
            print("Data preparation complete!")

    except ValueError as e:
        print("\n--- A ValueError Occurred ---")
        print(f"Error: {e}")
        print("\nThis might mean some of the column names in 'columns_to_read' do not exist in the CSV file.")
        print("Please double-check the list of columns from 'check_file.py' against the 'columns_to_read' list in this script.")
    except Exception as e:
        print(f"An unexpected error occurred during data processing: {e}")