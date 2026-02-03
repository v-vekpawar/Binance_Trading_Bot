# Binance Futures Trading Bot

A production-ready Python trading bot for interacting with the Binance Futures Testnet (USDT-M). This bot features a clean, modular architecture with comprehensive validation, error handling, and logging.

## Features

- ✅ **Order Types**: Market and Limit orders
- ✅ **Order Sides**: Buy and Sell
- ✅ **Robust Validation**: Input validation for all order parameters
- ✅ **Comprehensive Logging**: File and console logging with rotation
- ✅ **Error Handling**: Graceful handling of API, network, and validation errors
- ✅ **CLI Interface**: User-friendly command-line interface with argparse
- ✅ **Clean Architecture**: Separation of concerns with modular design
- ✅ **Security**: Environment-based credential management (no hardcoded keys)

## Architecture

The application follows a clean, layered architecture:

```
trading_bot/
├── bot/
│   ├── __init__.py           # Package initialization
│   ├── client.py             # Binance API client (API layer)
│   ├── orders.py             # Order management (Business logic)
│   ├── validators.py         # Input validation (Validation layer)
│   └── logging_config.py     # Logging configuration
├── cli.py                    # CLI interface (Presentation layer)
├── requirements.txt          # Python dependencies
├── README.md                 # This file
└── logs/                     # Log files (auto-created)
    └── app.log
```

### Layer Responsibilities

1. **API Layer** (`client.py`): 
   - HTTP communication with Binance API
   - Request signing and authentication
   - Low-level error handling

2. **Business Logic** (`orders.py`):
   - High-level order operations
   - Order result formatting
   - Coordination between validation and API layers

3. **Validation Layer** (`validators.py`):
   - Input parameter validation
   - Type checking and conversion
   - Business rule enforcement

4. **Presentation Layer** (`cli.py`):
   - User interaction
   - Command-line argument parsing
   - Result display

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- Binance Futures Testnet account
- API Key and Secret from [Binance Futures Testnet](https://testnet.binancefuture.com)

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd trading_bot
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API credentials**:
   
   Create a `.env` file in the project root or export environment variables:
   
   ```bash
   export BINANCE_API_KEY="your_api_key_here"
   export BINANCE_API_SECRET="your_api_secret_here"
   ```
   
   Or on Windows (Command Prompt):
   ```cmd
   set BINANCE_API_KEY=your_api_key_here
   set BINANCE_API_SECRET=your_api_secret_here
   ```
   
   Or on Windows (PowerShell):
   ```powershell
   $env:BINANCE_API_KEY="your_api_key_here"
   $env:BINANCE_API_SECRET="your_api_secret_here"
   ```

   **⚠️ Security Note**: Never commit your API keys to version control. Add `.env` to `.gitignore`.

## Usage

### Basic Command Structure

#### Placing Order Command
```bash
python cli.py place --symbol <SYMBOL> --side <BUY|SELL> --type <MARKET|LIMIT> --quantity <AMOUNT> [--price <PRICE>]
```

#### View Open-Orders Command
```bash
python cli.py open-orders
python cli.py open-orders --symbol BTCUSDT
```

#### Get Order Status Command
```bash
python cli.py order-status --symbol BTCUSDT --order-id 123456789
```

#### Get Cancel Order Command
```bash
python cli.py cancel --symbol BTCUSDT --order-id 123456789 
```

### Command-Line Arguments

| Argument | Required | Description | Example |
|----------|----------|-------------|---------|
| `--symbol` | Yes | Trading pair symbol | `BTCUSDT` |
| `--side` | Yes | Order side (BUY or SELL) | `BUY` |
| `--type` | Yes | Order type (MARKET or LIMIT) | `LIMIT` |
| `--quantity` | Yes | Order quantity | `0.001` |
| `--price` | Conditional* | Order price | `50000` |
| `--time-in-force` | No | Time in force for LIMIT orders | `GTC` |
| `--log-level` | No | Logging level | `DEBUG` |
| `--production` | No | Use production (default: testnet) | - |

*Required for LIMIT orders, ignored for MARKET orders

### Example Commands

#### 1. Market Buy Order

Place a market buy order for 0.001 BTC:

```bash
python cli.py place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**Expected Output**:
```
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║        Binance Futures Trading Bot v1.0.0                ║
║        Testnet Environment                               ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝

Environment: TESTNET
Log Level: INFO

Testing API connection...
✅ Connection successful

Order Parameters:
------------------------------------------------------------
Symbol:       BTCUSDT
Side:         BUY
Type:         MARKET
Quantity:     0.001
------------------------------------------------------------

Proceed with order? (yes/no): yes

✅ Order Placed Successfully
============================================================
Order ID: 123456789
Symbol: BTCUSDT
Side: BUY
Type: MARKET
Status: FILLED
Original Quantity: 0.001
Executed Quantity: 0.001
Average Price: 50000.00
Cumulative Quote: 50.00
============================================================
```

#### 2. Limit Sell Order

Place a limit sell order for 0.1 ETH at $2000:

```bash
python cli.py place --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 2000
```

**Expected Output**:
```
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║        Binance Futures Trading Bot v1.0.0                ║
║        Testnet Environment                               ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝

Environment: TESTNET
Log Level: INFO

Testing API connection...
✅ Connection successful

Order Parameters:
------------------------------------------------------------
Symbol:       ETHUSDT
Side:         SELL
Type:         LIMIT
Quantity:     0.1
Price:        2000.0
Time in Force: GTC
------------------------------------------------------------

Proceed with order? (yes/no): yes

✅ Order Placed Successfully
============================================================
Order ID: 987654321
Symbol: ETHUSDT
Side: SELL
Type: LIMIT
Status: NEW
Original Quantity: 0.1
Executed Quantity: 0
Price: 2000.0
============================================================
```

#### 3. With Debug Logging

Enable detailed logging for troubleshooting:

```bash
python cli.py place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-level DEBUG
```

### Help

Display all available options:

```bash
python cli.py --help
```

## Log Files

Logs are automatically written to `logs/app.log` with the following features:

- **Rotation**: Automatic rotation at 10MB with 5 backup files
- **Format**: Timestamp, level, file, line number, and message
- **Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Dual Output**: Both file and console (console shows INFO and above)

### Example Log Output

#### Market Order Log
```
2025-01-28 10:30:45 - trading_bot - INFO - orders.py:45 - ============================================================
2025-01-28 10:30:45 - trading_bot - INFO - orders.py:46 - ORDER REQUEST
2025-01-28 10:30:45 - trading_bot - INFO - orders.py:47 - ============================================================
2025-01-28 10:30:45 - trading_bot - INFO - orders.py:56 - Symbol: BTCUSDT
2025-01-28 10:30:45 - trading_bot - INFO - orders.py:57 - Side: BUY
2025-01-28 10:30:45 - trading_bot - INFO - orders.py:58 - Type: MARKET
2025-01-28 10:30:45 - trading_bot - INFO - orders.py:59 - Quantity: 0.001
2025-01-28 10:30:45 - trading_bot - INFO - orders.py:62 - ------------------------------------------------------------
2025-01-28 10:30:45 - trading_bot - INFO - client.py:156 - Creating MARKET BUY order for BTCUSDT
2025-01-28 10:30:45 - trading_bot - INFO - client.py:157 - Quantity: 0.001
2025-01-28 10:30:45 - trading_bot - DEBUG - client.py:114 - Request: POST https://testnet.binancefuture.com/fapi/v1/order
2025-01-28 10:30:45 - trading_bot - DEBUG - client.py:115 - Parameters: {...}
2025-01-28 10:30:46 - trading_bot - DEBUG - client.py:128 - Response status: 200
2025-01-28 10:30:46 - trading_bot - DEBUG - client.py:129 - Response body: {...}
2025-01-28 10:30:46 - trading_bot - INFO - orders.py:74 - ORDER PLACED SUCCESSFULLY
2025-01-28 10:30:46 - trading_bot - INFO - orders.py:75 - ============================================================
2025-01-28 10:30:46 - trading_bot - INFO - orders.py:76 - Order ID: 123456789
2025-01-28 10:30:46 - trading_bot - INFO - orders.py:77 - Client Order ID: abc123xyz
2025-01-28 10:30:46 - trading_bot - INFO - orders.py:78 - Status: FILLED
2025-01-28 10:30:46 - trading_bot - INFO - orders.py:79 - Executed Qty: 0.001
2025-01-28 10:30:46 - trading_bot - INFO - orders.py:83 - Average Price: 50000.00
2025-01-28 10:30:46 - trading_bot - INFO - orders.py:85 - ============================================================
```

#### Limit Order Log
```
2025-01-28 10:35:12 - trading_bot - INFO - orders.py:45 - ============================================================
2025-01-28 10:35:12 - trading_bot - INFO - orders.py:46 - ORDER REQUEST
2025-01-28 10:35:12 - trading_bot - INFO - orders.py:47 - ============================================================
2025-01-28 10:35:12 - trading_bot - INFO - orders.py:56 - Symbol: ETHUSDT
2025-01-28 10:35:12 - trading_bot - INFO - orders.py:57 - Side: SELL
2025-01-28 10:35:12 - trading_bot - INFO - orders.py:58 - Type: LIMIT
2025-01-28 10:35:12 - trading_bot - INFO - orders.py:59 - Quantity: 0.1
2025-01-28 10:35:12 - trading_bot - INFO - orders.py:61 - Price: 2000.0
2025-01-28 10:35:12 - trading_bot - INFO - orders.py:62 - ------------------------------------------------------------
2025-01-28 10:35:12 - trading_bot - INFO - client.py:156 - Creating LIMIT SELL order for ETHUSDT
2025-01-28 10:35:12 - trading_bot - INFO - client.py:157 - Quantity: 0.1, Price: 2000.0
2025-01-28 10:35:12 - trading_bot - DEBUG - client.py:114 - Request: POST https://testnet.binancefuture.com/fapi/v1/order
2025-01-28 10:35:12 - trading_bot - DEBUG - client.py:115 - Parameters: {...}
2025-01-28 10:35:13 - trading_bot - DEBUG - client.py:128 - Response status: 200
2025-01-28 10:35:13 - trading_bot - DEBUG - client.py:129 - Response body: {...}
2025-01-28 10:35:13 - trading_bot - INFO - orders.py:74 - ORDER PLACED SUCCESSFULLY
2025-01-28 10:35:13 - trading_bot - INFO - orders.py:75 - ============================================================
2025-01-28 10:35:13 - trading_bot - INFO - orders.py:76 - Order ID: 987654321
2025-01-28 10:35:13 - trading_bot - INFO - orders.py:77 - Client Order ID: xyz789abc
2025-01-28 10:35:13 - trading_bot - INFO - orders.py:78 - Status: NEW
2025-01-28 10:35:13 - trading_bot - INFO - orders.py:79 - Executed Qty: 0
2025-01-28 10:35:13 - trading_bot - INFO - orders.py:85 - ============================================================
```

## Design Decisions & Assumptions

### Architecture Decisions

1. **Layered Architecture**: Separation of concerns for maintainability and testability
2. **Direct REST API**: Using `requests` library for maximum control and transparency
3. **Synchronous Design**: Simple, blocking I/O suitable for CLI use case
4. **Environment Variables**: Secure credential management following 12-factor app principles

### Validation Strategy

- **Fail-fast**: Validate all inputs before making API calls
- **Type Safety**: Convert and validate types explicitly
- **User-friendly Errors**: Clear error messages for validation failures

### Error Handling

- **Layered Exceptions**: Custom exceptions at each layer
- **Graceful Degradation**: Informative error messages without crashes
- **Comprehensive Logging**: All errors logged with context

### Assumptions

1. **Testnet by Default**: Safer for development and testing
2. **GTC Time-in-Force**: Good-Till-Cancelled is the most common use case
3. **USDT-M Futures**: Focuses on USDT-margined futures contracts
4. **Positive Quantities**: All quantities must be positive numbers
5. **Price Required for Limits**: LIMIT orders always require a price

## Testing with Binance Testnet

1. Visit [Binance Futures Testnet](https://testnet.binancefuture.com)
2. Create an account (no KYC required)
3. Generate API keys from the account settings
4. Fund your testnet account using the faucet
5. Test orders risk-free with fake money

## Error Handling Examples

### Missing API Credentials
```
❌ Error: API credentials not found. Please set BINANCE_API_KEY and BINANCE_API_SECRET environment variables.
```

### Invalid Symbol
```
❌ Validation Error: Symbol is too short (minimum 6 characters)
```

### Price Required for Limit
```
❌ Validation Error: Price is required for LIMIT orders
```

### Network Error
```
❌ Error: Connection error - please check your network
```

### API Rate Limit
```
❌ Error: API Error (code -1003): Too many requests
```

## Extending the Application

### Adding New Order Types

1. Update `OrderType` enum in `validators.py`
2. Add validation logic in `OrderValidator`
3. Update `create_order` method in `client.py`
4. Add CLI arguments in `cli.py`

### Adding Stop-Loss Orders (Bonus Feature Example)

```python
# In validators.py
class OrderType(str, Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_MARKET = "STOP_MARKET"
    STOP_LIMIT = "STOP_LIMIT"

# In client.py
def create_order(self, ..., stop_price: Optional[float] = None):
    if order_type in ["STOP_MARKET", "STOP_LIMIT"]:
        params["stopPrice"] = stop_price
```

## Troubleshooting

### Common Issues

1. **Import Errors**:
   - Ensure you're in the project root directory
   - Activate your virtual environment
   - Reinstall dependencies: `pip install -r requirements.txt`

2. **API Connection Failures**:
   - Check your internet connection
   - Verify API credentials are set correctly
   - Ensure Binance Testnet is operational

3. **Permission Errors on Logs**:
   - Ensure the `logs/` directory has write permissions
   - On Unix: `chmod 755 logs/`

4. **Invalid Signature Errors**:
   - Verify your API secret is correct
   - Check system time is synchronized (NTP)

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer

This software is for educational purposes only. Trading cryptocurrencies carries risk. Always test thoroughly on testnet before using real funds. The authors are not responsible for any financial losses.

## Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Submit a pull request
- Contact: v.vekp4w4r@gmail.com

## Roadmap

- [ ] WebSocket support for real-time updates
- [ ] Advanced order types (OCO, Trailing Stop)
- [ ] Position management
- [ ] Strategy backtesting
- [ ] Web dashboard UI
- [ ] Database integration for trade history
- [ ] Multi-account support

---

**Built with ❤️ for the trading community**