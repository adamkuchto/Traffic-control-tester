#!/usr/bin/env python3

"""
Narzędzia do testowania opóźnień, strat pakietów i przepustowości
z użyciem TC oraz analizy wyników.
"""
import subprocess
import time
import json
import re
import sys
import traceback
from interfaces import get_interfaces
from tests_params import TESTS, REGEX_RTT_STRIP

IFACE = get_interfaces()
if not IFACE:
    print("Nie podano interfejsu — zakończono.")
    sys.exit(1)

TARGET = input(
    "Podaj adres docelowy do testu ping (np. 8.8.8.8 lub domena): ").strip()
if not TARGET:
    print("Nie podano adresu docelowego — zakończono.")
    sys.exit(1)


def run(cmd):
    """Uruchamia polecenie systemowe i zwraca wynik."""

    try:
        process = subprocess.run(
            cmd,
            shell=True,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        return process.returncode, process.stdout.strip(), process.stderr.strip()

    except FileNotFoundError as e:
        return -1, "", f"Nie znaleziono polecenia: {e}"

    except OSError as e:
        return -2, "", f"Błąd systemowy: {e}"

    except subprocess.CalledProcessError as e:
        return e.returncode or -3, (e.stdout or "").strip(), (e.stderr or "").strip()

def setup_tc(iface, delay, loss, rate):
    """
    Konfiguruje kształtowanie ruchu (Traffic Control) na interfejsie sieciowym
    przy użyciu HTB + NETEM.

    Args:
        iface (str): Nazwa interfejsu sieciowego (np. "eth0").
        delay (str): Opóźnienie pakietów (np. "100ms").
        loss (str): Procent strat pakietów (np. "0.1%").
        rate (str): Limit przepustowości (np. "10mbit").
    """
    run(f"tc qdisc del dev {iface} root || true")

    steps = [
        f"tc qdisc add dev {iface} root handle 1: htb default 12",
        f"tc class add dev {iface} parent 1: classid 1:1 htb rate {rate}",
        f"tc qdisc add dev {iface} parent 1:1 handle 10: netem delay {delay} loss {loss}",
    ]

    for cmd in steps:
        code, out, err = run(cmd)

        if code != 0:
            print(f"[ERROR] Komenda nie powiodła się: {cmd!r}")
            print(f" stdout: {out}")
            print(f" stderr: {err}")
            sys.exit(1)


def clear_tc(iface):
    """Czyści konfigurację TC."""

    code, _, err = run(f"tc qdisc del dev {iface} root || true")

    if code != 0:
        print(f"[ERROR] Nie udało się wyczyścić TC dla {iface!r}: {err}")

def measure_ping(target, count=10):
    """Uruchamia ping i zwraca średnie wartości RTT (ms)."""

    code, out, err = run(f"ping -c {count} {target}")

    if code != 0:
        print(f"[ERROR] Ping nie powiodło się dla {target!r}: {err}")
        return {"min_ms": None, "avg_ms": None, "max_ms": None}

    match = re.search(REGEX_RTT_STRIP, out)

    if match:
        return {
            "min_ms": float(match.group(1)),
            "avg_ms": float(match.group(2)),
            "max_ms": float(match.group(3)),
        }

    print(f"[WARN] Nie udało się sparsować wyniku ping:\n{out!r}")
    return {"min_ms": None, "avg_ms": None, "max_ms": None}


results = []
print("TEST KSZTAŁTOWANIA RUCHU (tc/netem)")

for i, test in enumerate(TESTS, 1):
    print(f"\n[{i}] delay = {test['delay']}, loss = {test['loss']}, rate = {test['rate']}")
    setup_tc(IFACE, test["delay"], test["loss"], test["rate"])
    time.sleep(1)

    ping_stats = measure_ping(TARGET)
    print(f"   Średnie opóźnienie: {ping_stats['avg_ms']} ms")

    result = {**test, **ping_stats}
    results.append(result)

clear_tc(IFACE)

try:
    print("\nRAPORT Z TESTÓW")
    for r in results:
        try:
            print(
                f"{r['delay']:>6} | "
                f"loss={r['loss']:>4} | "
                f"rate={r['rate']:>8} | "
                f"avg_ping={r['avg_ms']:>6.2f} ms"
            )
        except (KeyError, TypeError, ValueError) as e:
            print(f"ERROR: nie można przetworzyć rekordu {r!r}: {e}", file=sys.stderr)

except OSError as e:
    print(f"FATAL: błąd podczas generowania raportu: {e}", file=sys.stderr)

# Zapis do pliku JSON
try:
    with open("tc_test_report.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4)
    print("\n Zapisano raport do: tc_test_report.json")
except (OSError, IOError) as e:
    print(f"Błąd zapisu pliku: {e}", file=sys.stderr)
    traceback.print_exc()
except (TypeError, ValueError) as e:
    print(f"Błąd podczas serializacji danych do JSON: {e}", file=sys.stderr)
    traceback.print_exc()
