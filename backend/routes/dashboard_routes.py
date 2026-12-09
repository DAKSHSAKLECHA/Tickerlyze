from concurrent.futures import ThreadPoolExecutor, wait
from threading import Lock
from flask import Blueprint, jsonify
from services import stock_service
from services import database

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")

MARKET_INDEXES = {
    "^GSPC": "S&P 500",
    "^DJI": "Dow Jones",
    "^IXIC": "NASDAQ",
    "^NSEI": "NIFTY 50",
}

# Keep a fixed pool across requests. A request-scoped executor waits for slow
# workers on exit, even after a timeout. Share unfinished work across refreshes.
_executor = ThreadPoolExecutor(max_workers=len(MARKET_INDEXES))
_futures = {}
_futures_lock = Lock()
INDEX_WAIT_SECONDS = 10


def _fetch_index(symbol, name):
    try:
        quote = stock_service.get_quote(symbol)
        return {
            "symbol": symbol,
            "name": name,
            "price": quote.get("currentPrice"),
            "fetchedAt": quote.get("fetchedAt"), "stale": quote.get("stale", False),
            "priceAsOf": quote.get("priceAsOf"),
            "change": quote.get("change"),
            "changePercent": quote.get("changePercent"),
        }
    except Exception:
        return {"symbol": symbol, "name": name, "error": "Market data temporarily unavailable. Please try again in a few minutes."}


@dashboard_bp.route("/overview", methods=["GET"])
def market_overview():
    with _futures_lock:
        futures = {}
        for symbol, name in MARKET_INDEXES.items():
            future = _futures.get(symbol)
            if future is None or future.done():
                future = _futures[symbol] = _executor.submit(_fetch_index, symbol, name)
            futures[symbol] = future

    done, _ = wait(futures.values(), timeout=INDEX_WAIT_SECONDS)
    results = {
        symbol: future.result() if future in done else {
            "symbol": symbol, "name": MARKET_INDEXES[symbol],
            "error": "Market data is taking too long. Please refresh in a moment.",
        }
        for symbol, future in futures.items()
    }

    # preserve original display order
    indexes = [results[symbol] for symbol in MARKET_INDEXES]

    watchlist = database.watchlist()
    analyses = [record for record in database.recent_analyses(50)
                if (record.get('analysis') or {}).get('methodVersion') == 'grounded-facts-3'][:5]

    return jsonify({
        "marketIndexes": indexes,
        "watchlistCount": len(watchlist),
        "recentAnalyses": analyses[:5],
    })
