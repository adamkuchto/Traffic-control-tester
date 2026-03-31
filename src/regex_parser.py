import re

def parse_tc_output(text: str):
    """Parsuje output tc i zwraca wszystkie ustawienia jako dict."""

    result = {
        "htb": {},
        "netem": {},
    }

    # --- HTB ---
    htb = re.search(r"qdisc htb.*?(?=qdisc|$)", text, re.S)
    if htb:
        block = htb.group(0)

        result["htb"]["rate"] = (
            m.group(1) if (m := re.search(r"rate (\S+)", block)) else None
        )
        result["htb"]["ceil"] = (
            m.group(1) if (m := re.search(r"ceil (\S+)", block)) else None
        )
        result["htb"]["default_class"] = (
            m.group(1) if (m := re.search(r"default (\d+)", block)) else None
        )

        result["htb"]["sent_bytes"] = (
            int(m.group(1)) if (m := re.search(r"Sent (\d+) bytes", block)) else None
        )
        result["htb"]["sent_pkts"] = (
            int(m.group(1)) if (m := re.search(r"(\d+) pkt", block)) else None
        )
        result["htb"]["dropped"] = (
            int(m.group(1)) if (m := re.search(r"dropped (\d+)", block)) else None
        )
        result["htb"]["overlimits"] = (
            int(m.group(1)) if (m := re.search(r"overlimits (\d+)", block)) else None
        )

    # --- NETEM ---
    netem = re.search(r"qdisc netem.*?(?=qdisc|$)", text, re.S)
    if netem:
        block = netem.group(0)

        # delay + jitter
        m = re.search(r"delay ([0-9.]+ms)(?: ([0-9.]+ms))?", block)
        if m:
            result["netem"]["delay"] = m.group(1)
            result["netem"]["jitter"] = m.group(2) if m.group(2) else None

        # basic impairments
        for name in ["loss", "duplicate", "corrupt"]:
            m = re.search(fr"{name} ([0-9.]+%)", block)
            if m:
                result["netem"][name] = m.group(1)

        # packet limit
        m = re.search(r"limit (\d+)", block)
        result["netem"]["limit"] = int(m.group(1)) if m else None

        # stats
        result["netem"]["sent_bytes"] = (
            int(m.group(1)) if (m := re.search(r"Sent (\d+) bytes", block)) else None
        )
        result["netem"]["sent_pkts"] = (
            int(m.group(1)) if (m := re.search(r"(\d+) pkt", block)) else None
        )
        result["netem"]["dropped"] = (
            int(m.group(1)) if (m := re.search(r"dropped (\d+)", block)) else None
        )

    return result
