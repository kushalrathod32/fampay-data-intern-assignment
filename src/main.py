"""Main script to run the data processing pipeline:"""
import os
import pandas as pd
import requests
# Import the logic from the processor file
from processor import resample_monthly, calculate_manual_indicators, write_files

def download_data():
    """
    If the dataset is not present locally, download it
    """
    url = "https://raw.githubusercontent.com/sandeep-tt/tt-intern-dataset/main/output_file.csv"
    if not os.path.exists('data'):
        os.makedirs('data')

    target_path = "data/stock_data.csv"
    if not os.path.exists(target_path):
        print("Downloading dataset...")
        response = requests.get(url)
        if response.status_code == 200:
            with open(target_path, 'wb') as f:
                f.write(response.content)
            print("Download complete.")
    else:
        print("Dataset already exists locally.")

def main():
    """
    Main function to run the data processing pipeline.
    """
    # Ensure data is present
    download_data()

    # Load the data
    print("Loading data...")
    df = pd.read_csv("data/stock_data.csv")
    df['date'] = pd.to_datetime(df['date'])

    # Resample to Monthly
    print("Resampling to monthly OHLC...")
    df_monthly = resample_monthly(df)

    # Calculate manual indicators (SMA/EMA)
    print("Calculating SMA and EMA using manual formulas...")
    results = []
    for ticker, group in df_monthly.groupby('ticker'):
        # We use .copy() to avoid Pandas warnings
        processed_group = calculate_manual_indicators(group.copy())
        results.append(processed_group)

    final_df = pd.concat(results)

    # Step 5: Save the 10 separate CSVs
    print("Writing output files...")
    write_files(final_df)
    print("Pipeline finished successfully!")

if __name__ == "__main__":
    main()
