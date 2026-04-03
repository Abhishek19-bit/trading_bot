# Binance Futures Testnet Trading Bot

A clean, production-style Python CLI for placing orders on the **Binance Futures Testnet (USDT-M)**.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST client wrapper (signs & sends all requests)
│   ├── orders.py          # Order placement / cancel / list logic
│   ├── validators.py      # Input validation (raises ValidationError on bad input)
│   └── logging_config.py  # Rotating file logger + clean console logger
├── cli.py                 # CLI entry point (argparse)
├── logs/
│   └── trading_bot.log    # Auto-created; sample log included
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Create a Binance Futures Testnet account

1. Go to <https://testnet.binancefuture.com>
2. Sign up / log in with GitHub.
3. Navigate to **API Keys** → **Generate** a key pair.
4. Keep the **API Key** and **Secret Key** handy.

### 2. Clone & install

```bash
git clone https://github.com/<your-username>/trading-bot.git
cd trading-bot
pip install -r requirements.txt
```

### 3. Set credentials

```bash
# Option A – environment variables (recommended)
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"

# Option B – pass flags at runtime (see examples below)
```

---

## Usage

```
python cli.py <command> [options]
```

### Commands

| Command   | Description                |
|-----------|----------------------------|
| `place`   | Place a new order          |
| `cancel`  | Cancel an open order       |
| `orders`  | List current open orders   |

### Global flags

| Flag            | Default         | Description                         |
|-----------------|-----------------|-------------------------------------|
| `--api-key`     | `$BINANCE_API_KEY`    | Binance Testnet API key        |
| `--api-secret`  | `$BINANCE_API_SECRET` | Binance Testnet API secret     |
| `--log-level`   | `INFO`          | `DEBUG / INFO / WARNING / ERROR`    |

---

## Examples

### Place a MARKET BUY order

```bash
python cli.py place --symbol BTCUSDT --side BUY --type MARKET --qty 0.001
```

**Output:**

```
── Order Request Summary ─────────────────
   symbol          : BTCUSDT
   side            : BUY
   type            : MARKET
   quantity        : 0.001
──────────────────────────────────────────

┌─────────────────────────────────────────┐
│           ORDER RESPONSE                │
├─────────────────────────────────────────┤
│  Order ID      : 3865432               │
│  Symbol        : BTCUSDT               │
│  Side          : BUY                   │
│  Type          : MARKET                │
│  Status        : FILLED                │
│  Quantity      : 0.001                 │
│  Executed Qty  : 0.001                 │
│  Avg Price     : 83412.50              │
└─────────────────────────────────────────┘

✅  Order placed successfully! Status: FILLED
```

---

### Place a LIMIT SELL order

```bash
python cli.py place --symbol BTCUSDT --side SELL --type LIMIT --qty 0.001 --price 90000
```

---

### Place a STOP order (bonus)

```bash
python cli.py place --symbol ETHUSDT --side BUY --type STOP --qty 0.01 --price 1920 --stop-price 1950
```

---

### Place a STOP_MARKET order (bonus)

```bash
python cli.py place --symbol BTCUSDT --side SELL --type STOP_MARKET --qty 0.001 --stop-price 75000
```

---

### List open orders

```bash
python cli.py orders --symbol BTCUSDT
```

---

### Cancel an order

```bash
python cli.py cancel --symbol BTCUSDT --order-id 3865432
```

---

## Logging

All API requests, responses, and errors are written to **`logs/trading_bot.log`** automatically.

- File log: `DEBUG` level and above (full detail)
- Console: `WARNING` and above (keeps CLI output clean)
- Rotating log: 5 MB per file, 3 backup files retained

Sample log entries are pre-populated in `logs/trading_bot.log` showing a MARKET order (FILLED) and a LIMIT order (NEW → CANCELED).

---

## Error Handling

| Scenario              | Behaviour                                         |
|-----------------------|---------------------------------------------------|
| Missing price for LIMIT order | Prints a clear error, exits with code 1  |
| Invalid symbol / qty  | ValidationError with descriptive message          |
| API rejection (4xx)   | Prints HTTP status + Binance error body           |
| Network timeout       | `requests.RequestException` caught, logged        |
| Missing credentials   | Checked before any API call; prints usage hint    |

---

## Assumptions

- Uses the **USDT-M Futures Testnet** (`https://testnet.binancefuture.com`).
- Quantities / prices are passed as-is to Binance; precision must satisfy the symbol's exchange info rules (e.g. BTC qty step = 0.001).
- `STOP` orders use `timeInForce=GTC` by default.
- No dependency on `python-binance`; uses only `requests` (pure REST) for transparency and minimal footprint.

---

## Requirements

```
requests>=2.31.0
```

Python 3.8+ required.
