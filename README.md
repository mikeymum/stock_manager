
# Stock Manager

A simple Python Tkinter app to track your stock portfolio value. Enter stock tickers and quantities, see a table of holdings, total value, and a line chart of value over time. Data is saved in a local JSON file.

## Features
- Add stocks by ticker and quantity
- Fetches live prices and historical data (Finnhub API)
- Table with checkboxes to include/exclude stocks from total
- Total value calculation (supports USD/AUD)
- Line chart of portfolio value over time
- Data saved in `stocks.json`
- API key is securely loaded from a `.env` file (not committed)

## Requirements
- Python 3.8+
- requests
- python-dotenv

## Setup & Usage
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   python -m pip install python-dotenv
   ```
2. Create a `.env` file in the project root with your Finnhub API key:
   ```env
   FINNHUB_API_KEY=your_finnhub_api_key_here
   ```
3. Run the app:
   ```bash
   python app.py
   ```

## Security Note
- **Never commit your `.env` file or API keys to GitHub.**
- The `.env` file is included in `.gitignore` by default.

## API
- Price and historical data are fetched using the [Finnhub API](https://finnhub.io/). You need a free API key from their website.
