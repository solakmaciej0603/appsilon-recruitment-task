# backend/check_file.py
import pandas as pd

file_path = 'occurrence.csv'

try:
    print(f"Inspecting file: {file_path}")
    
    # Read only the header row to get column names
    # Assuming comma separator by default for a .csv file
    columns = pd.read_csv(file_path, sep=',', nrows=0).columns.tolist()
    
    print("\n--- Detected Column Names ---")
    print(columns)
    print(f"\nSuccessfully found {len(columns)} columns using a COMMA separator.")
    print("\nThis looks correct. You should use sep=',' in the main script.")

except Exception as e:
    print(f"\n--- An error occurred ---")
    print(e)
    print("\nThis might mean the separator is not a comma, or the file is corrupted.")
    print("Please open 'occurrence.csv' in a simple text editor (like Notepad or VS Code) to see the raw text and check what character separates the values.")