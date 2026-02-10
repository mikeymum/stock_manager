import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import requests
import tkinter.simpledialog as simpledialog
from datetime import datetime

DATA_FILE = 'stocks.json'

class StockManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title('Stock Manager')
        self.stocks = []
        self.history = []
        self.finnhub_api_key = 'd65pkohr01qiish0kfr0d65pkohr01qiish0kfrg'
        self.currency = tk.StringVar(value='USD')
        self.load_data()
        self.create_widgets()
        self.update_table()
        self.update_chart()

    def create_widgets(self):
        frame = ttk.Frame(self.root)
        frame.pack(padx=10, pady=10, fill='x')

        ttk.Label(frame, text='Ticker:').grid(row=0, column=0)
        self.ticker_entry = ttk.Entry(frame, width=10)
        self.ticker_entry.grid(row=0, column=1)
        ttk.Label(frame, text='Quantity:').grid(row=0, column=2)
        self.qty_entry = ttk.Entry(frame, width=10)
        self.qty_entry.grid(row=0, column=3)
        add_btn = ttk.Button(frame, text='Add', command=self.add_stock)
        add_btn.grid(row=0, column=4, padx=5)

        # Currency selector
        ttk.Label(frame, text='Currency:').grid(row=0, column=5)
        currency_cb = ttk.Combobox(frame, textvariable=self.currency, values=['USD', 'AUD'], width=5, state='readonly')
        currency_cb.grid(row=0, column=6, padx=5)
        currency_cb.bind('<<ComboboxSelected>>', lambda e: self.update_table() or self.update_chart())

        self.tree = ttk.Treeview(self.root, columns=('Ticker', 'Quantity', 'Price', 'Value', 'Include'), show='headings')
        for col in self.tree['columns']:
            self.tree.heading(col, text=col)
        self.tree.pack(padx=10, pady=10, fill='x')
        self.tree.bind('<ButtonRelease-1>', self.toggle_include)

        self.total_label = ttk.Label(self.root, text='Total Value: $0.00')
        self.total_label.pack(pady=5)

        self.chart_canvas = tk.Canvas(self.root, width=400, height=200, bg='white')
        self.chart_canvas.pack(padx=10, pady=10)

    def add_stock(self):
        query = self.ticker_entry.get().strip()
        try:
            qty = float(self.qty_entry.get())
        except ValueError:
            messagebox.showerror('Error', 'Invalid quantity')
            return
        if not query:
            messagebox.showerror('Error', 'Ticker or name required')
            return
        # Search for matching tickers using Finnhub API
        if not self.finnhub_api_key:
            self.finnhub_api_key = simpledialog.askstring('Finnhub API Key', 'Enter your free Finnhub API key (get one at https://finnhub.io):')
            if not self.finnhub_api_key:
                messagebox.showerror('Error', 'API key required')
                return
        try:
            url = f'https://finnhub.io/api/v1/search?q={query}&token={self.finnhub_api_key}'
            r = requests.get(url)
            r.raise_for_status()
            data = r.json()
            results = data.get('result', [])
        except Exception as e:
            messagebox.showerror('Error', f'Failed to search for tickers (Finnhub):\n{e}')
            return
        if not results:
            messagebox.showerror('Error', 'No matching stocks found')
            return
        # Build a list of display names for selection
        choices = [f"{item.get('symbol','')} - {item.get('description','')} ({item.get('type','')})" for item in results]
        # Show a selection dialog
        selected = self.ask_user_to_pick(choices)
        if selected is None:
            return  # User cancelled
        picked = results[selected]
        ticker = picked.get('symbol')
        price = self.fetch_price(ticker)
        if price is None:
            messagebox.showerror('Error', f'Could not fetch price for {ticker}')
            return
        self.stocks.append({'ticker': ticker, 'qty': qty, 'price': price, 'include': True})
        self.save_data()
        self.update_table()
        self.update_chart()

    def ask_user_to_pick(self, choices):
        # Simple dialog to pick from a list
        pick_win = tk.Toplevel(self.root)
        pick_win.title('Select Stock')
        pick_win.grab_set()
        tk.Label(pick_win, text='Select the stock to add:').pack(padx=10, pady=5)
        listbox = tk.Listbox(pick_win, width=60, height=min(10, len(choices)))
        for c in choices:
            listbox.insert(tk.END, c)
        listbox.pack(padx=10, pady=5)
        selected = {'idx': None}
        def on_ok():
            sel = listbox.curselection()
            if sel:
                selected['idx'] = sel[0]
                pick_win.destroy()
        def on_cancel():
            pick_win.destroy()
        btn_frame = tk.Frame(pick_win)
        btn_frame.pack(pady=5)
        tk.Button(btn_frame, text='OK', command=on_ok).pack(side='left', padx=5)
        tk.Button(btn_frame, text='Cancel', command=on_cancel).pack(side='left', padx=5)
        pick_win.wait_window()
        return selected['idx']

    def fetch_price(self, ticker):
        # Use Finnhub API for price
        if not self.finnhub_api_key:
            return None
        try:
            url = f'https://finnhub.io/api/v1/quote?symbol={ticker}&token={self.finnhub_api_key}'
            r = requests.get(url)
            r.raise_for_status()
            data = r.json()
            price = data.get('c')  # 'c' is current price
            if price is not None:
                return float(price)
            return None
        except Exception:
            return None

    def update_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        total = 0
        fx = self.get_fx_rate()
        for i, stock in enumerate(self.stocks):
            price = stock['price'] * fx if stock['include'] else 0
            value = stock['qty'] * price if stock['include'] else 0
            self.tree.insert('', 'end', iid=i, values=(stock['ticker'], stock['qty'], f"{self.currency.get()} {price:.2f}", f"{self.currency.get()} {value:.2f}", '✔' if stock['include'] else '✖'))
            total += value
        self.total_label.config(text=f'Total Value: {self.currency.get()} {total:.2f}')
        self.history.append({'time': datetime.now().isoformat(), 'value': total})
        if len(self.history) > 50:
            self.history = self.history[-50:]
        self.save_data()

    def toggle_include(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            idx = int(item)
            self.stocks[idx]['include'] = not self.stocks[idx]['include']
            self.save_data()
            self.update_table()
            self.update_chart()

    def update_chart(self):
        self.chart_canvas.delete('all')
        # Show last 7 days
        hist = self.get_7day_history()
        if len(hist) < 2:
            return
        w, h = 400, 200
        vals = [x['value'] for x in hist]
        minv, maxv = min(vals), max(vals)
        if maxv == minv:
            maxv += 1
        points = [((i/(len(vals)-1))*w, h - ((v-minv)/(maxv-minv))*h) for i, v in enumerate(vals)]
        for i in range(1, len(points)):
            self.chart_canvas.create_line(*points[i-1], *points[i], fill='blue', width=2)

    def get_7day_history(self):
        # Fetch historical prices for each stock for last 7 days, sum portfolio value per day
        from datetime import timedelta
        import time
        days = 7
        fx = self.get_fx_rate()
        now = datetime.now()
        dates = [(now - timedelta(days=i)).date() for i in reversed(range(days))]
        values = []
        for d in dates:
            total = 0
            for stock in self.stocks:
                if not stock.get('include', True):
                    continue
                hist = self.fetch_stock_history(stock['ticker'], d, d)
                if hist:
                    price = hist[0] * fx
                    total += stock['qty'] * price
            values.append({'time': d.isoformat(), 'value': total})
        return values

    def fetch_stock_history(self, ticker, start_date, end_date):
        # Returns list of closing prices for the date range (one per day)
        try:
            from datetime import datetime
            import time
            start_unix = int(time.mktime(datetime.combine(start_date, datetime.min.time()).timetuple()))
            end_unix = int(time.mktime(datetime.combine(end_date, datetime.max.time()).timetuple()))
            url = f'https://finnhub.io/api/v1/stock/candle?symbol={ticker}&resolution=D&from={start_unix}&to={end_unix}&token={self.finnhub_api_key}'
            r = requests.get(url)
            r.raise_for_status()
            data = r.json()
            if data.get('s') == 'ok':
                return data.get('c', [])
            return []
        except Exception:
            return []

    def get_fx_rate(self):
        # Returns FX rate for selected currency (USD=1, AUD=USD to AUD)
        if self.currency.get() == 'USD':
            return 1.0
        try:
            url = f'https://finnhub.io/api/v1/forex/rates?base=USD&token={self.finnhub_api_key}'
            r = requests.get(url)
            r.raise_for_status()
            data = r.json()
            return data['quote'].get('AUD', 1.0)
        except Exception:
            return 1.0

    def load_data(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r') as f:
                data = json.load(f)
                self.stocks = data.get('stocks', [])
                self.history = data.get('history', [])

    def save_data(self):
        with open(DATA_FILE, 'w') as f:
            json.dump({'stocks': self.stocks, 'history': self.history}, f)

def main():
    root = tk.Tk()
    app = StockManagerApp(root)
    root.mainloop()

if __name__ == '__main__':
    main()
