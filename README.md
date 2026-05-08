# 📊 CryptoNotify V2.0

Cryptocurrency price alert bot that fetches real-time data from **CoinMarketCap** and sends beautifully formatted **LINE Flex Messages** to your LINE account.

## ✨ Features

- 🔄 Real-time cryptocurrency price tracking via CoinMarketCap API
- 📱 LINE Flex Message with dark-themed UI design
- 📈 24-hour price change tracking with color-coded indicators
- 🎯 Customizable cryptocurrency watchlist
- 🔐 Secure API key management with `.env`

## 🎨 Alert Indicators

| Emoji | Condition |
|-------|-----------|
| 💩 | Price dropped > 30% |
| ⚠️ | Price dropped > 10% |
| 🔻 | Price dropped (< 10%) |
| 🟢 | Price increased (< 10%) |
| 🔥 | Price increased > 10% |
| 🚀 | Price increased > 30% |

## 📋 Prerequisites

- Python 3.8+
- [CoinMarketCap API Key](https://coinmarketcap.com/api/)
- [LINE Messaging API Channel](https://developers.line.biz/)

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/CryptoNotify-V2.0.git
cd CryptoNotify-V2.0
```

### 2. Install dependencies

```bash
pip install requests python-dotenv urllib3
```

### 3. Configure environment variables

Copy the example file and fill in your API keys:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# CoinMarketCap API
CMC_API_KEY=your_coinmarketcap_api_key_here

# LINE Messaging API
LINE_CHANNEL_ACCESS_TOKEN=your_line_channel_access_token_here
LINE_USER_ID=your_line_user_id_here
```

### 4. Run the script

```bash
python CoinMarketCap_Price_Alert.py
```

## ⚙️ Configuration

Edit the `listcrypto` list in `CoinMarketCap_Price_Alert.py` to customize which cryptocurrencies to track:

```python
listcrypto = [
    'Bitcoin', 'Ethereum', 'BNB', 'Cardano',
    'Dogecoin', 'PancakeSwap', 'Solana', 'The Sandbox'
]
```

## 📁 Project Structure

```
CryptoNotify-V2.0/
├── CoinMarketCap_Price_Alert.py   # Main script
├── .env                           # API keys (not tracked by git)
├── .env.example                   # Environment variable template
├── .gitignore                     # Git ignore rules
└── README.md                      # This file
```

## 📄 License

This project is open source and available under the [MIT License](LICENSE).
