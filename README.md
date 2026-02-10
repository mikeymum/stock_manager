# Stock Manager

A simple Python Tkinter app to track your stock portfolio value. Enter stock tickers and quantities, see a table of holdings, total value, and a line chart of value over time. Data is saved in a local JSON file.

## Features
- Add stocks by ticker and quantity
- Fetches live prices (Yahoo Finance API)
- Table with checkboxes to include/exclude stocks from total
- Total value calculation
- Line chart of portfolio value over time
- Data saved in `stocks.json`

## Requirements
- Python 3.8+
- requests

## Usage
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the app:
   ```bash
   python app.py
   ```

## Note
- Price fetching uses Yahoo Finance public API (no key required, but may be rate-limited).
- For production, replace with a more robust API.
