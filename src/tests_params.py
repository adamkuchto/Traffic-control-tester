"""Zestaw stałych używanych w testach sieciowych"""

TESTS = [
    {"delay": "50ms",  "loss": "0%",  "rate": "1mbit"},
    {"delay": "100ms", "loss": "1%",  "rate": "512kbit"},
    {"delay": "200ms", "loss": "5%",  "rate": "256kbit"},
]

"""
Regex do znalezienia i zapisania w osobnych grupach
czterech wartości związanych z opóźnieniem sieciowym.
- min (minimalny czas)
- avg (średni czas)
- max (maksymalny czas)
- mdev (odchylenie standardowe)
"""
REGEX_RTT_STRIP = r"rtt min/avg/max/mdev = ([^/]*)/([^/]*)/([^/]*)/"
