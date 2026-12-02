#!/usr/bin/env python3
"""Collect manually verified referral offers and append them to the app CSV."""

import argparse
import csv
import sys
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "app" / "src" / "main" / "assets" / "referral_links.csv"
FIELDS = [
    "Name",
    "ReferralLink",
    "PromoCode",
    "Payout",
    "Region",
    "Badge",
    "Description",
    "Tags",
    "Icon",
    "Rating",
    "Reviews",
    "TermsHighlight",
    "LinkInstructions",
    "SourceURL",
]


def is_http_url(value):
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def prompt(label, default=""):
    value = input(f"{label}{f' [{default}]' if default else ''}: ").strip()
    return value or default


def collect_offer(region):
    name = prompt("Casino/operator name")
    if not name:
        return None

    referral_link = prompt("Your full personal referral URL")
    if not is_http_url(referral_link):
        raise ValueError("Referral URL must be a full http:// or https:// URL.")

    source_url = prompt("Official public page showing the offer (optional)")
    if source_url and not is_http_url(source_url):
        raise ValueError("Source URL must be a full http:// or https:// URL.")

    return {
        "Name": name,
        "ReferralLink": referral_link,
        "PromoCode": prompt("Promo code (optional)"),
        "Payout": prompt("Reward/bonus (optional)", "Bonus Available"),
        "Region": prompt("Country/market", region),
        "Badge": prompt("Short badge (optional)", "Casino offer"),
        "Description": prompt("Offer description (optional)"),
        "Tags": prompt("Semicolon-separated tags", "casino; referral"),
        "Icon": prompt("Icon name", "dice"),
        "Rating": "",
        "Reviews": "",
        "TermsHighlight": prompt("Eligibility/important terms (optional)"),
        "LinkInstructions": prompt("How to find/copy your referral link (optional)"),
        "SourceURL": source_url,
    }


def read_existing(path):
    if not path.exists():
        return [], list(FIELDS)

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            return [], list(FIELDS)
        fields = list(reader.fieldnames)
        for field in FIELDS:
            if field not in fields:
                fields.append(field)
        rows = [{field: row.get(field, "") or "" for field in fields} for row in reader]
        return rows, fields


def append_offers(path, offers):
    rows, fields = read_existing(path)
    existing = {
        (row.get("Name", "").strip().casefold(), row.get("Region", "").strip().casefold())
        for row in rows
    }

    for offer in offers:
        key = (offer["Name"].strip().casefold(), offer["Region"].strip().casefold())
        if key in existing:
            raise ValueError(
                f"An offer for {offer['Name']} in {offer['Region']} already exists. "
                "Update the CSV manually if its details have changed."
            )
        existing.add(key)
        rows.append(offer)

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(
        description="Enter verified referral offers and append them to the app CSV."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"CSV output path (default: {DEFAULT_OUTPUT})",
    )
    parser.add_argument(
        "--region",
        default="Pakistan",
        help="Default country/market for new entries (default: Pakistan)",
    )
    args = parser.parse_args()

    print("Enter details you verified yourself. This tool does not create accounts or scrape sites.")
    print(f"CSV output: {args.output}")
    offers = []
    try:
        while True:
            print("\nEnter an offer (leave the operator name blank to finish).")
            offer = collect_offer(args.region)
            if offer is None:
                break
            offers.append(offer)
    except (EOFError, KeyboardInterrupt):
        print("\nInput cancelled; no offers were saved.")
        return 1
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if not offers:
        print("No offers added.")
        return 0

    try:
        append_offers(args.output, offers)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Added {len(offers)} offer(s) to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
