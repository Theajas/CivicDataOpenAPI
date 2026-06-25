"""Mock civic election datasets for development and demo."""

from __future__ import annotations

import numpy as np
import pandas as pd

REGIONS = [
    "California",
    "Texas",
    "New York",
    "Florida",
    "Pennsylvania",
    "Ohio",
    "Georgia",
    "Michigan",
    "North Carolina",
    "Arizona",
]

ELECTION_TYPES = ["General", "Primary", "Special", "Municipal"]
PARTIES = ["Democratic", "Republican", "Independent", "Green", "Libertarian"]

# Approximate centroids for geographic scatter
REGION_COORDS = {
    "California": (36.7783, -119.4179),
    "Texas": (31.9686, -99.9018),
    "New York": (43.2994, -74.2179),
    "Florida": (27.6648, -81.5158),
    "Pennsylvania": (41.2033, -77.1945),
    "Ohio": (40.4173, -82.9071),
    "Georgia": (32.1656, -82.9001),
    "Michigan": (44.3148, -85.6024),
    "North Carolina": (35.7596, -79.0193),
    "Arizona": (34.0489, -111.0937),
}


def generate_turnout_data(seed: int = 42) -> pd.DataFrame:
    """Generate voter turnout records across regions and election cycles."""
    rng = np.random.default_rng(seed)
    rows = []
    dates = pd.date_range("2018-11-06", "2024-11-05", freq="6MS")

    for region in REGIONS:
        base_rate = rng.uniform(0.45, 0.72)
        for date in dates:
            for election_type in ELECTION_TYPES:
                if election_type == "Municipal" and date.month not in (3, 11):
                    continue
                registered = int(rng.integers(800_000, 4_500_000))
                noise = rng.normal(0, 0.04)
                turnout_rate = float(np.clip(base_rate + noise, 0.28, 0.85))
                votes_cast = int(registered * turnout_rate)
                rows.append(
                    {
                        "region": region,
                        "date": date.strftime("%Y-%m-%d"),
                        "election_type": election_type,
                        "registered_voters": registered,
                        "votes_cast": votes_cast,
                        "turnout_rate": round(turnout_rate * 100, 2),
                        "early_votes": int(votes_cast * rng.uniform(0.15, 0.45)),
                        "mail_in_votes": int(votes_cast * rng.uniform(0.08, 0.25)),
                    }
                )

    return pd.DataFrame(rows)


def generate_locations_data(seed: int = 43) -> pd.DataFrame:
    """Generate polling location records with coordinates."""
    rng = np.random.default_rng(seed)
    rows = []
    location_id = 1

    for region in REGIONS:
        lat_base, lon_base = REGION_COORDS[region]
        count = rng.integers(12, 28)
        for i in range(count):
            rows.append(
                {
                    "location_id": f"LOC-{location_id:05d}",
                    "region": region,
                    "name": f"{region} Community Center #{i + 1}",
                    "address": f"{rng.integers(100, 9999)} Civic Ave",
                    "city": region.split()[0],
                    "latitude": round(lat_base + rng.uniform(-1.2, 1.2), 4),
                    "longitude": round(lon_base + rng.uniform(-1.2, 1.2), 4),
                    "capacity": int(rng.integers(200, 2500)),
                    "accessibility": rng.choice(["Full", "Partial", "Limited"], p=[0.7, 0.2, 0.1]),
                    "status": rng.choice(["Active", "Active", "Active", "Closed"], p=[0.85, 0.05, 0.05, 0.05]),
                    "date": rng.choice(["2024-11-05", "2024-03-05", "2022-11-08", "2020-11-03"]),
                    "election_type": rng.choice(ELECTION_TYPES),
                }
            )
            location_id += 1

    return pd.DataFrame(rows)


def generate_results_data(seed: int = 44) -> pd.DataFrame:
    """Generate election results by region, party, and contest."""
    rng = np.random.default_rng(seed)
    rows = []
    contests = ["President", "Senate", "Governor", "House District", "Mayor"]

    for region in REGIONS:
        for date in ["2020-11-03", "2022-11-08", "2024-11-05"]:
            for election_type in ["General", "Primary"]:
                if election_type == "Primary" and date.endswith("11-05"):
                    continue
                contest = rng.choice(contests)
                total_votes = int(rng.integers(200_000, 2_000_000))
                party_shares = rng.dirichlet(np.ones(len(PARTIES)))
                for party, share in zip(PARTIES, party_shares):
                    votes = int(total_votes * share)
                    rows.append(
                        {
                            "region": region,
                            "date": date,
                            "election_type": election_type,
                            "contest": contest,
                            "party": party,
                            "candidate": f"{party[:3]}. Candidate {rng.integers(1, 9)}",
                            "votes": votes,
                            "vote_share": round(share * 100, 2),
                            "winner": False,
                        }
                    )
                # Mark winner per contest group
                idx = len(rows) - len(PARTIES)
                winner_idx = idx + int(np.argmax(party_shares))
                rows[winner_idx]["winner"] = True

    return pd.DataFrame(rows)


def get_all_datasets() -> dict[str, pd.DataFrame]:
    """Return all mock datasets keyed by endpoint name."""
    return {
        "turnout": generate_turnout_data(),
        "locations": generate_locations_data(),
        "results": generate_results_data(),
    }
