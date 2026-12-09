from services.bounded_work import fanout
from flask import Blueprint, jsonify
from services import stock_service
from services import database

from utils.validation import symbol as valid_symbol

earnings_bp = Blueprint("earnings", __name__, url_prefix="/api/earnings")


@earnings_bp.route("/<symbol>", methods=["GET"])
def get_earnings(symbol):
    symbol = valid_symbol(symbol)
    try:
        next_date = stock_service.get_next_earnings_date(symbol)
        return jsonify({"symbol": symbol.upper(), "nextEarningsDate": next_date,
                        "status": "available" if next_date else "unknown"})
    except Exception:
        return jsonify({"error": "Earnings dates are temporarily unavailable."}), 503


def _fetch_earnings(symbol):
    try:
        next_date = stock_service.get_next_earnings_date(symbol)
    except Exception:
        return _unavailable(symbol)
    return {"symbol": symbol, "nextEarningsDate": next_date,
            "status": "available" if next_date else "unknown"}


def _unavailable(symbol):
    return {"symbol": symbol, "nextEarningsDate": None, "status": "unavailable"}


@earnings_bp.route("/watchlist/upcoming", methods=["GET"])
def upcoming_for_watchlist():
    """Returns next earnings dates for every symbol currently on the watchlist."""
    watchlist = database.watchlist()
    symbols = [item.get("symbol") if isinstance(item, dict) else item for item in watchlist]

    if not symbols:
        return jsonify({"upcoming": []})

    results = fanout.batch(symbols, lambda symbol: ('earnings', symbol),
                           _fetch_earnings, _unavailable, timeout=10)

    results.sort(key=lambda r: (r["nextEarningsDate"] is None, r["nextEarningsDate"]))
    return jsonify({"upcoming": results})
