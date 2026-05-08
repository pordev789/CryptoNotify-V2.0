import os
import datetime
import requests
from requests import Session
from requests.exceptions import ConnectionError, Timeout, TooManyRedirects
from dotenv import load_dotenv
import urllib3

# ─── Load Environment Variables ──────────────────────────────────────────────
load_dotenv()

CMC_API_KEY = os.getenv('CMC_API_KEY')
LINE_CHANNEL_ACCESS_TOKEN = os.getenv('LINE_CHANNEL_ACCESS_TOKEN')
LINE_USER_ID = os.getenv('LINE_USER_ID')


# ─── CoinMarketCap API ──────────────────────────────────────────────────────
def getapi_coinmarketcap():
    """Fetch cryptocurrency data from CoinMarketCap API (no file write)."""
    url = 'https://pro-api.coinmarketcap.com/v1/cryptocurrency/listings/latest'
    parameters = {
        'start': '1',
        'limit': '5000',
        'convert': 'USD'
    }
    headers = {
        'Accepts': 'application/json',
        'X-CMC_PRO_API_KEY': CMC_API_KEY,
    }

    session = Session()
    session.headers.update(headers)

    try:
        response = session.get(url, params=parameters)
        data = response.json()['data']
        print(f'✅ Fetched {len(data)} cryptocurrencies from CoinMarketCap')
        return data
    except (ConnectionError, Timeout, TooManyRedirects) as e:
        print(f'❌ API Error: {e}')
        return []


# ─── Helper Functions ────────────────────────────────────────────────────────
def get_status_emoji(change_24h):
    """Return emoji based on 24h price change percentage."""
    if change_24h < -30:
        return '💩'
    elif change_24h < -10:
        return '⚠️'
    elif change_24h < 0:
        return '🔻'
    elif change_24h > 30:
        return '🚀'
    elif change_24h > 10:
        return '🔥'
    else:
        return '🟢'


def get_change_color(change_24h):
    """Return hex color based on 24h change percentage."""
    if change_24h < -30:
        return '#D32F2F'   # Deep red
    elif change_24h < -10:
        return '#F44336'   # Red
    elif change_24h < 0:
        return '#EF5350'   # Light red
    elif change_24h > 30:
        return '#00C853'   # Bright green
    elif change_24h > 10:
        return '#FF9800'   # Orange (hot)
    else:
        return '#4CAF50'   # Green


def format_price(price):
    """Format price with appropriate decimal places based on magnitude."""
    price_str = str(price)
    if price_str.startswith('0.0000'):
        return '{:,.7f}'.format(price)
    elif price_str.startswith('0.000'):
        return '{:,.6f}'.format(price)
    elif price_str.startswith('0.00'):
        return '{:,.5f}'.format(price)
    elif price_str.startswith('0.0'):
        return '{:,.4f}'.format(price)
    elif price_str.startswith('0.'):
        return '{:,.3f}'.format(price)
    else:
        return '{:,.2f}'.format(price)


# ─── LINE Flex Message Builder ───────────────────────────────────────────────
def build_flex_message(crypto_list, datetime_str):
    """Build a LINE Flex Message bubble for crypto price alert."""

    # ── Build each crypto row ────────────────────────────────────────────
    crypto_rows = []
    for i, crypto in enumerate(crypto_list):
        emoji = get_status_emoji(crypto['change'])
        change_color = get_change_color(crypto['change'])
        change_sign = '+' if crypto['change'] >= 0 else ''
        change_text = '{}{:.2f}%'.format(change_sign, crypto['change'])

        # Separator between rows
        if i > 0:
            crypto_rows.append({
                "type": "separator",
                "color": "#1E1E2E",
                "margin": "sm"
            })

        row = {
            "type": "box",
            "layout": "horizontal",
            "contents": [
                {
                    "type": "text",
                    "text": emoji,
                    "size": "sm",
                    "flex": 0,
                    "gravity": "center"
                },
                {
                    "type": "text",
                    "text": crypto['symbol'],
                    "size": "sm",
                    "weight": "bold",
                    "color": "#E0E0E0",
                    "flex": 2,
                    "gravity": "center",
                    "margin": "sm"
                },
                {
                    "type": "text",
                    "text": "$" + crypto['price'],
                    "size": "xs",
                    "align": "end",
                    "color": "#B0B0B0",
                    "flex": 4,
                    "gravity": "center"
                },
                {
                    "type": "text",
                    "text": change_text,
                    "size": "xs",
                    "align": "end",
                    "weight": "bold",
                    "color": change_color,
                    "flex": 3,
                    "gravity": "center"
                }
            ],
            "margin": "sm",
            "paddingTop": "6px",
            "paddingBottom": "6px"
        }
        crypto_rows.append(row)

    # ── Assemble body contents ───────────────────────────────────────────
    body_contents = [
        # Column header
        {
            "type": "box",
            "layout": "horizontal",
            "contents": [
                {
                    "type": "text",
                    "text": "  ",
                    "size": "xxs",
                    "flex": 0,
                    "color": "#666666"
                },
                {
                    "type": "text",
                    "text": "COIN",
                    "size": "xxs",
                    "weight": "bold",
                    "color": "#666666",
                    "flex": 2,
                    "margin": "sm"
                },
                {
                    "type": "text",
                    "text": "PRICE (USD)",
                    "size": "xxs",
                    "weight": "bold",
                    "align": "end",
                    "color": "#666666",
                    "flex": 4
                },
                {
                    "type": "text",
                    "text": "24H CHG",
                    "size": "xxs",
                    "weight": "bold",
                    "align": "end",
                    "color": "#666666",
                    "flex": 3
                }
            ],
            "paddingBottom": "10px"
        },
        {
            "type": "separator",
            "color": "#333344"
        }
    ]
    body_contents.extend(crypto_rows)

    # ── Build the Bubble ─────────────────────────────────────────────────
    bubble = {
        "type": "bubble",
        "size": "mega",
        "styles": {
            "header": {"backgroundColor": "#0A0E27"},
            "body":   {"backgroundColor": "#12152B"},
            "footer": {"backgroundColor": "#0A0E27"}
        },
        "header": {
            "type": "box",
            "layout": "vertical",
            "contents": [
                {
                    "type": "box",
                    "layout": "horizontal",
                    "contents": [
                        {
                            "type": "text",
                            "text": "📊",
                            "size": "xl",
                            "flex": 0,
                            "gravity": "center"
                        },
                        {
                            "type": "text",
                            "text": "Crypto Price Alert",
                            "weight": "bold",
                            "size": "lg",
                            "color": "#FFFFFF",
                            "margin": "md",
                            "gravity": "center"
                        }
                    ]
                },
                {
                    "type": "text",
                    "text": "🗓️ " + datetime_str,
                    "size": "xs",
                    "color": "#8888AA",
                    "margin": "lg"
                },
                {
                    "type": "box",
                    "layout": "horizontal",
                    "contents": [
                        {
                            "type": "text",
                            "text": "💩>-30%",
                            "size": "xxs",
                            "color": "#666688",
                            "flex": 1,
                            "align": "center"
                        },
                        {
                            "type": "text",
                            "text": "⚠️>-10%",
                            "size": "xxs",
                            "color": "#666688",
                            "flex": 1,
                            "align": "center"
                        },
                        {
                            "type": "text",
                            "text": "🔥>+10%",
                            "size": "xxs",
                            "color": "#666688",
                            "flex": 1,
                            "align": "center"
                        },
                        {
                            "type": "text",
                            "text": "🚀>+30%",
                            "size": "xxs",
                            "color": "#666688",
                            "flex": 1,
                            "align": "center"
                        }
                    ],
                    "margin": "md",
                    "paddingTop": "4px"
                }
            ],
            "paddingAll": "18px"
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "contents": body_contents,
            "paddingAll": "18px",
            "spacing": "none"
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "contents": [
                {
                    "type": "text",
                    "text": "Data from CoinMarketCap",
                    "size": "xxs",
                    "color": "#555577",
                    "align": "center"
                }
            ],
            "paddingAll": "12px"
        }
    }

    return {
        "type": "flex",
        "altText": "📊 Crypto Price Alert - " + datetime_str,
        "contents": bubble
    }


# ─── Send LINE Message ──────────────────────────────────────────────────────
def sendline(flex_message):
    """Send Flex Message via LINE Messaging API (push message)."""
    api_url = 'https://api.line.me/v2/bot/message/push'

    headers = {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer ' + LINE_CHANNEL_ACCESS_TOKEN
    }

    payload = {
        "to": LINE_USER_ID,
        "messages": [flex_message]
    }

    try:
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        response = requests.post(api_url, headers=headers, verify=False, json=payload)

        if response.status_code == 200:
            print('✅ LINE Flex Message sent successfully')
        else:
            print(f'❌ LINE API Error: {response.status_code} - {response.text}')
    except Exception as err:
        print(f'❌ Error sending LINE message: {err}')


# ─── Main ────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    # List of cryptocurrencies to track
    listcrypto = [
        'Bitcoin', 'Ethereum', 'BNB', 'Cardano',
        'Dogecoin', 'PancakeSwap', 'Solana', 'The Sandbox'
    ]

    # Fetch data from CoinMarketCap (no file write)
    coinmarketcap_data = getapi_coinmarketcap()

    if not coinmarketcap_data:
        print('❌ No data received from CoinMarketCap. Exiting.')
        exit(1)

    print(f'📋 Tracking: {listcrypto}')

    # Get current datetime
    datetime_str = datetime.datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    # Match & collect crypto data
    crypto_results = []
    for crypto_name in listcrypto:
        for coin in coinmarketcap_data:
            if coin['name'] == crypto_name:
                price = coin['quote']['USD']['price']
                change_24h = coin['quote']['USD']['percent_change_24h']

                crypto_results.append({
                    'name': coin['name'],
                    'symbol': coin['symbol'],
                    'price': format_price(price),
                    'change': change_24h
                })
                break

    if crypto_results:
        # Build Flex Message & send
        flex_msg = build_flex_message(crypto_results, datetime_str)
        sendline(flex_msg)
    else:
        print('❌ No matching cryptocurrencies found in API data.')
