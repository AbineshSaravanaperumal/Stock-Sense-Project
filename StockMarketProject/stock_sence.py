import dash
from dash import dcc, html, Input, Output
import yfinance as yf
import plotly.graph_objs as go
import pandas as pd
import numpy as np

# ---------------- STOCK LIST ----------------
STOCKS = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NVDA", "JPM", "V", "UNH",
    "PG", "HD", "MA", "XOM", "LLY", "KO", "PFE", "PEP", "DIS", "INTC",
    "ADBE", "NFLX", "NKE", "CSCO", "MRK", "ABT", "T", "CRM", "WMT", "ORCL",
    "COST", "MCD", "BMY", "CVX", "HON", "AVGO", "QCOM", "TXN", "IBM", "AMD",
    "UPS", "LIN", "PM", "NEE", "CAT", "AMAT", "GS", "DE", "AXP", "RTX"
]

# ---------------- APP SETUP ----------------
app = dash.Dash(__name__)
app.title = "💹 Stock Sence: Stock Analysis Dashboard"

# ---------------- LAYOUT ----------------
app.layout = html.Div(
    style={
        'backgroundColor': '#0d1117',
        'color': 'white',
        'fontFamily': 'Segoe UI, sans-serif',
        'padding': '20px'
    },
    children=[
        html.H1("💹 Stock Sence AI Stock Analysis Dashboard",
                style={'textAlign': 'center', 'color': '#00ffcc', 'marginBottom': '20px'}),

        html.P("Compare and Explore Live Stock Market Data in Real-Time",
               style={'textAlign': 'center', 'fontSize': '18px', 'color': '#cccccc'}),

        html.Div([
            html.Div([
                html.Label("Select First Stock:", style={'fontWeight': 'bold'}),
                dcc.Dropdown(
                    id='stock1-dropdown',
                    options=[{'label': s, 'value': s} for s in STOCKS],
                    value='AAPL',
                    clearable=False,
                    style={'width': '100%', 'color': 'black'}
                )
            ], style={'width': '45%', 'display': 'inline-block', 'padding': '10px'}),

            html.Div([
                html.Label("Select Second Stock:", style={'fontWeight': 'bold'}),
                dcc.Dropdown(
                    id='stock2-dropdown',
                    options=[{'label': s, 'value': s} for s in STOCKS],
                    value='MSFT',
                    clearable=False,
                    style={'width': '100%', 'color': 'black'}
                )
            ], style={'width': '45%', 'display': 'inline-block', 'padding': '10px'}),
        ], style={'textAlign': 'center'}),

        html.Div(id='error-msg', style={'textAlign': 'center', 'color': 'red', 'marginTop': '10px'}),
        html.Div(id='graphs-container', children=[], style={'marginTop': '20px'})
    ]
)

# ---------------- CALLBACK ----------------
@app.callback(
    [Output('graphs-container', 'children'),
     Output('error-msg', 'children')],
    [Input('stock1-dropdown', 'value'),
     Input('stock2-dropdown', 'value')]
)
def update_graphs(stock1, stock2):
    try:
        # Fetch stock data for both stocks
        def get_data(stock):
            df = yf.Ticker(stock).history(period="1y")
            df['MA20'] = df['Close'].rolling(window=20).mean()
            df['MA50'] = df['Close'].rolling(window=50).mean()
            df['Returns'] = df['Close'].pct_change()
            df['Volatility'] = df['Returns'].rolling(window=20).std()
            return df

        df1 = get_data(stock1)
        df2 = get_data(stock2)

        if df1.empty or df2.empty:
            raise ValueError("Data not available")

        # ---------------- INTERACTIVE GRAPHS ----------------
        # 1️⃣ Price Comparison
        price_fig = go.Figure()
        price_fig.add_trace(go.Scatter(x=df1.index, y=df1['Close'], mode='lines', name=f'{stock1} Close', line=dict(width=3)))
        price_fig.add_trace(go.Scatter(x=df2.index, y=df2['Close'], mode='lines', name=f'{stock2} Close', line=dict(width=3)))
        price_fig.update_layout(
            title=f"{stock1} vs {stock2} - Price Comparison",
            template='plotly_dark',
            hovermode='x unified',
            transition_duration=500,
            height=450
        )

        # 2️⃣ Moving Averages (Stock 1)
        ma_fig = go.Figure()
        ma_fig.add_trace(go.Scatter(x=df1.index, y=df1['MA20'], name=f'{stock1} MA20', line=dict(color='#ffaa00')))
        ma_fig.add_trace(go.Scatter(x=df1.index, y=df1['MA50'], name=f'{stock1} MA50', line=dict(color='#00bfff')))
        ma_fig.update_layout(title=f"{stock1} - Moving Averages", template='plotly_dark', height=400)

        # 3️⃣ Daily Returns Comparison
        ret_fig = go.Figure()
        ret_fig.add_trace(go.Scatter(x=df1.index, y=df1['Returns'], name=f'{stock1} Returns', line=dict(color='#ff00ff')))
        ret_fig.add_trace(go.Scatter(x=df2.index, y=df2['Returns'], name=f'{stock2} Returns', line=dict(color='#00ff99')))
        ret_fig.update_layout(title="Daily Returns Comparison", template='plotly_dark', height=400)

        # 4️⃣ Volatility Comparison
        vol_fig = go.Figure()
        vol_fig.add_trace(go.Scatter(x=df1.index, y=df1['Volatility'], name=f'{stock1} Volatility', line=dict(color='#ff4444')))
        vol_fig.add_trace(go.Scatter(x=df2.index, y=df2['Volatility'], name=f'{stock2} Volatility', line=dict(color='#44ff44')))
        vol_fig.update_layout(title="Volatility Comparison", template='plotly_dark', height=400)

        # 5️⃣ Volume Comparison
        volume_fig = go.Figure()
        volume_fig.add_trace(go.Bar(x=df1.index, y=df1['Volume'], name=f'{stock1} Volume', marker_color='#1f77b4', opacity=0.6))
        volume_fig.add_trace(go.Bar(x=df2.index, y=df2['Volume'], name=f'{stock2} Volume', marker_color='#ff7f0e', opacity=0.6))
        volume_fig.update_layout(title="Trading Volume Comparison", template='plotly_dark', barmode='overlay', height=400)

        # ---------------- INTERACTIVE CARDS ----------------
        graphs = html.Div([
            html.Div([
                html.Details([
                    html.Summary("💰 Price Comparison", style=summary_style('#00ffcc')),
                    dcc.Graph(figure=price_fig)
                ]),
                html.Details([
                    html.Summary("📊 Moving Averages", style=summary_style('#ffaa00')),
                    dcc.Graph(figure=ma_fig)
                ]),
                html.Details([
                    html.Summary("📈 Daily Returns", style=summary_style('#ff00ff')),
                    dcc.Graph(figure=ret_fig)
                ]),
                html.Details([
                    html.Summary("⚡ Volatility Trend", style=summary_style('#ff4444')),
                    dcc.Graph(figure=vol_fig)
                ]),
                html.Details([
                    html.Summary("📦 Trading Volume", style=summary_style('#1f77b4')),
                    dcc.Graph(figure=volume_fig)
                ])
            ], style={'backgroundColor': '#161b22', 'padding': '20px', 'borderRadius': '15px',
                      'boxShadow': '0 0 20px rgba(0,255,255,0.2)'})
        ])

        return graphs, ""

    except Exception as e:
        return [], f"⚠️ Error fetching data: {str(e)}"


# ---------------- STYLE FUNCTION ----------------
def summary_style(color):
    return {
        'fontSize': '18px',
        'cursor': 'pointer',
        'color': color,
        'padding': '10px 0',
        'fontWeight': 'bold',
        'transition': '0.3s',
    }


if __name__ == "__main__":
    app.run(debug=True)
