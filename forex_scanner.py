#!/usr/bin/env python3
"""
Forex Scanner - Live Exchange Rate Tracker
Fetches real-time currency exchange rates using Alpha Vantage API
"""

import requests
import time
from datetime import datetime
from typing import Dict, List, Optional
import json


class ForexScanner:
    """Fetches and displays live forex exchange rates"""

    BASE_URL = "https://www.alphavantage.co/query"

    # Popular currency pairs to track
    DEFAULT_PAIRS = [
        ("EUR", "USD"),  # Euro to US Dollar
        ("GBP", "USD"),  # British Pound to US Dollar
        ("USD", "JPY"),  # US Dollar to Japanese Yen
        ("AUD", "USD"),  # Australian Dollar to US Dollar
        ("USD", "CAD"),  # US Dollar to Canadian Dollar
        ("USD", "CHF"),  # US Dollar to Swiss Franc
        ("NZD", "USD"),  # New Zealand Dollar to US Dollar
        ("EUR", "GBP"),  # Euro to British Pound
    ]

    def __init__(self, api_key: str):
        """
        Initialize the Forex Scanner

        Args:
            api_key: Your Alpha Vantage API key (get free at alphavantage.co)
        """
        self.api_key = api_key
        self.rates_cache = {}

    def fetch_exchange_rate(self, from_currency: str, to_currency: str) -> Optional[Dict]:
        """
        Fetch exchange rate for a currency pair

        Args:
            from_currency: Source currency code (e.g., 'USD')
            to_currency: Target currency code (e.g., 'EUR')

        Returns:
            Dictionary with rate data or None if request fails
        """
        params = {
            "function": "CURRENCY_EXCHANGE_RATE",
            "from_currency": from_currency,
            "to_currency": to_currency,
            "apikey": self.api_key
        }

        try:
            response = requests.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            # Check for error messages
            if "Error Message" in data:
                print(f"❌ Error: {data['Error Message']}")
                return None

            if "Note" in data:
                print(f"⚠️  API Limit: {data['Note']}")
                return None

            # Extract exchange rate data
            if "Realtime Currency Exchange Rate" in data:
                rate_data = data["Realtime Currency Exchange Rate"]
                return {
                    "from": rate_data["1. From_Currency Code"],
                    "to": rate_data["3. To_Currency Code"],
                    "rate": float(rate_data["5. Exchange Rate"]),
                    "bid": float(rate_data["8. Bid Price"]),
                    "ask": float(rate_data["9. Ask Price"]),
                    "timestamp": rate_data["6. Last Refreshed"],
                }

            return None

        except requests.exceptions.RequestException as e:
            print(f"❌ Network error: {e}")
            return None
        except (KeyError, ValueError, json.JSONDecodeError) as e:
            print(f"❌ Data parsing error: {e}")
            return None

    def scan_pairs(self, pairs: Optional[List[tuple]] = None, delay: float = 12.5) -> Dict:
        """
        Scan multiple currency pairs

        Args:
            pairs: List of (from, to) currency tuples. Uses defaults if None.
            delay: Delay between requests in seconds (Alpha Vantage free tier: 5 calls/min)

        Returns:
            Dictionary of currency pair results
        """
        if pairs is None:
            pairs = self.DEFAULT_PAIRS

        results = {}
        total = len(pairs)

        print(f"\n{'='*60}")
        print(f"🔍 Forex Scanner - Scanning {total} currency pairs")
        print(f"{'='*60}\n")

        for idx, (from_curr, to_curr) in enumerate(pairs, 1):
            pair_name = f"{from_curr}/{to_curr}"
            print(f"[{idx}/{total}] Fetching {pair_name}...", end=" ")

            rate_data = self.fetch_exchange_rate(from_curr, to_curr)

            if rate_data:
                results[pair_name] = rate_data
                print(f"✓ {rate_data['rate']:.4f}")
                self.rates_cache[pair_name] = rate_data
            else:
                print("✗ Failed")

            # Rate limiting: wait between requests (except for last one)
            if idx < total:
                time.sleep(delay)

        return results

    def display_results(self, results: Dict):
        """
        Display formatted results

        Args:
            results: Dictionary of currency pair results
        """
        if not results:
            print("\n⚠️  No results to display")
            return

        print(f"\n{'='*60}")
        print(f"📊 Forex Scanner Results")
        print(f"⏰ Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")

        # Table header
        print(f"{'Pair':<12} {'Rate':<12} {'Bid':<12} {'Ask':<12} {'Updated'}")
        print(f"{'-'*60}")

        # Table rows
        for pair_name, data in results.items():
            print(f"{pair_name:<12} {data['rate']:<12.4f} {data['bid']:<12.4f} "
                  f"{data['ask']:<12.4f} {data['timestamp']}")

        print(f"\n{'='*60}\n")

    def continuous_scan(self, pairs: Optional[List[tuple]] = None,
                       interval: int = 300, max_iterations: Optional[int] = None):
        """
        Continuously scan currency pairs at regular intervals

        Args:
            pairs: List of currency pairs to scan
            interval: Time between scans in seconds (default: 5 minutes)
            max_iterations: Maximum number of scans (None for infinite)
        """
        iteration = 0

        try:
            while max_iterations is None or iteration < max_iterations:
                iteration += 1
                print(f"\n🔄 Scan iteration #{iteration}")

                results = self.scan_pairs(pairs)
                self.display_results(results)

                if max_iterations is None or iteration < max_iterations:
                    print(f"⏳ Waiting {interval} seconds until next scan...")
                    print(f"   (Press Ctrl+C to stop)\n")
                    time.sleep(interval)

        except KeyboardInterrupt:
            print("\n\n⏹️  Scan stopped by user")
            print(f"   Completed {iteration} iteration(s)\n")


def main():
    """Main function to run the Forex Scanner"""

    print("="*60)
    print("💱 Forex Scanner - Live Exchange Rate Tracker")
    print("="*60)
    print("\nGet your free API key at: https://www.alphavantage.co/support/#api-key")
    print("Note: Free tier allows 5 API calls per minute, 500 per day\n")

    # Get API key from user
    api_key = input("Enter your Alpha Vantage API key: ").strip()

    if not api_key:
        print("❌ Error: API key is required")
        return

    # Initialize scanner
    scanner = ForexScanner(api_key)

    # Menu
    while True:
        print("\n" + "="*60)
        print("Options:")
        print("  1. Single scan (default pairs)")
        print("  2. Single scan (custom pairs)")
        print("  3. Continuous scan (default pairs)")
        print("  4. Continuous scan (custom pairs)")
        print("  5. Exit")
        print("="*60)

        choice = input("\nSelect option (1-5): ").strip()

        if choice == "1":
            results = scanner.scan_pairs()
            scanner.display_results(results)

        elif choice == "2":
            print("\nEnter currency pairs (e.g., EUR USD, GBP JPY)")
            print("Enter one pair per line. Press Enter on empty line when done:\n")

            pairs = []
            while True:
                pair_input = input(f"Pair {len(pairs)+1}: ").strip().upper()
                if not pair_input:
                    break

                parts = pair_input.split()
                if len(parts) == 2:
                    pairs.append(tuple(parts))
                else:
                    print("⚠️  Invalid format. Use: FROM_CURRENCY TO_CURRENCY")

            if pairs:
                results = scanner.scan_pairs(pairs)
                scanner.display_results(results)
            else:
                print("⚠️  No pairs entered")

        elif choice == "3":
            interval_input = input("Enter scan interval in seconds (default: 300): ").strip()
            interval = int(interval_input) if interval_input.isdigit() else 300

            max_iter_input = input("Enter max iterations (leave empty for infinite): ").strip()
            max_iter = int(max_iter_input) if max_iter_input.isdigit() else None

            scanner.continuous_scan(interval=interval, max_iterations=max_iter)

        elif choice == "4":
            print("\nEnter currency pairs (e.g., EUR USD, GBP JPY)")
            print("Enter one pair per line. Press Enter on empty line when done:\n")

            pairs = []
            while True:
                pair_input = input(f"Pair {len(pairs)+1}: ").strip().upper()
                if not pair_input:
                    break

                parts = pair_input.split()
                if len(parts) == 2:
                    pairs.append(tuple(parts))
                else:
                    print("⚠️  Invalid format. Use: FROM_CURRENCY TO_CURRENCY")

            if pairs:
                interval_input = input("Enter scan interval in seconds (default: 300): ").strip()
                interval = int(interval_input) if interval_input.isdigit() else 300

                max_iter_input = input("Enter max iterations (leave empty for infinite): ").strip()
                max_iter = int(max_iter_input) if max_iter_input.isdigit() else None

                scanner.continuous_scan(pairs=pairs, interval=interval, max_iterations=max_iter)
            else:
                print("⚠️  No pairs entered")

        elif choice == "5":
            print("\n👋 Goodbye!\n")
            break

        else:
            print("\n⚠️  Invalid option. Please select 1-5")


if __name__ == "__main__":
    main()
