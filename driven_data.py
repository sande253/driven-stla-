from __future__ import annotations

import hashlib
from dataclasses import dataclass
from random import Random


BASE_REGION_PROFILES = {
    "Delhi NCR": {
        "state_id": "INDL",
        "hub": "North Command Center",
        "nearby_markets": ["Gurugram", "Noida", "Faridabad", "Ghaziabad", "Sonipat", "Rohtak", "Meerut", "Panipat", "Karnal"],
        "monthly_inquiries": 1680,
        "wholesale_dispatch": 470,
        "sell_through": 78,
        "inquiry_to_booking": 11.2,
        "conversion_trend": "rising",
        "demand_direction": "rising",
        "buyer_class_mix": {"Top Tier": 38, "Roadster Tier": 22, "Practical Tier": 17, "Indian Loyalists": 8, "Anything Goes": 15},
        "competitor_gaps": {"pricing_gap": 68, "sentiment_failure": 72, "variant_mismatch": 57, "service_hole": 34},
    },
    "Mumbai": {
        "state_id": "INMH",
        "hub": "West Coast Command",
        "nearby_markets": ["Thane", "Navi Mumbai", "Kalyan", "Vasai", "Mira Road", "Dombivli", "Panvel", "Nashik Belt", "Aurangabad Belt"],
        "monthly_inquiries": 1510,
        "wholesale_dispatch": 425,
        "sell_through": 74,
        "inquiry_to_booking": 10.5,
        "conversion_trend": "flat",
        "demand_direction": "flat",
        "buyer_class_mix": {"Top Tier": 34, "Roadster Tier": 16, "Practical Tier": 20, "Indian Loyalists": 7, "Anything Goes": 23},
        "competitor_gaps": {"pricing_gap": 64, "sentiment_failure": 61, "variant_mismatch": 53, "service_hole": 42},
    },
    "Bangalore": {
        "state_id": "INKA",
        "hub": "Southern Tech Corridor",
        "nearby_markets": ["Whitefield", "Electronic City", "Mysuru", "Mangalore", "Hubballi", "Belagavi", "Tumakuru", "Hosur", "Yelahanka"],
        "monthly_inquiries": 1440,
        "wholesale_dispatch": 405,
        "sell_through": 81,
        "inquiry_to_booking": 12.3,
        "conversion_trend": "rising",
        "demand_direction": "rising",
        "buyer_class_mix": {"Top Tier": 29, "Roadster Tier": 14, "Practical Tier": 26, "Indian Loyalists": 9, "Anything Goes": 22},
        "competitor_gaps": {"pricing_gap": 58, "sentiment_failure": 66, "variant_mismatch": 62, "service_hole": 46},
    },
    "Hyderabad": {
        "state_id": "INTG",
        "hub": "Deccan Fulfillment Hub",
        "nearby_markets": ["Secunderabad", "Warangal", "Karimnagar", "Nizamabad", "Khammam", "Vijayawada Belt", "Guntur Belt", "Kurnool", "Tirupati Belt"],
        "monthly_inquiries": 1220,
        "wholesale_dispatch": 355,
        "sell_through": 69,
        "inquiry_to_booking": 9.8,
        "conversion_trend": "flat",
        "demand_direction": "flat",
        "buyer_class_mix": {"Top Tier": 24, "Roadster Tier": 15, "Practical Tier": 29, "Indian Loyalists": 10, "Anything Goes": 22},
        "competitor_gaps": {"pricing_gap": 62, "sentiment_failure": 59, "variant_mismatch": 67, "service_hole": 48},
    },
    "Pune": {
        "state_id": "INMH",
        "hub": "Western Growth Hub",
        "nearby_markets": ["PCMC", "Kolhapur", "Satara", "Solapur", "Ahmednagar", "Sangli", "Nagpur Belt", "Amravati Belt", "Jalgaon Belt"],
        "monthly_inquiries": 980,
        "wholesale_dispatch": 300,
        "sell_through": 72,
        "inquiry_to_booking": 10.1,
        "conversion_trend": "rising",
        "demand_direction": "rising",
        "buyer_class_mix": {"Top Tier": 22, "Roadster Tier": 17, "Practical Tier": 27, "Indian Loyalists": 11, "Anything Goes": 23},
        "competitor_gaps": {"pricing_gap": 65, "sentiment_failure": 56, "variant_mismatch": 63, "service_hole": 45},
    },
    "Jaipur": {
        "state_id": "INRJ",
        "hub": "Northwest Distribution Hub",
        "nearby_markets": ["Jodhpur", "Udaipur", "Kota", "Ajmer", "Bikaner", "Alwar", "Hisar Belt", "Karnal Belt", "Ambala Belt"],
        "monthly_inquiries": 860,
        "wholesale_dispatch": 290,
        "sell_through": 61,
        "inquiry_to_booking": 8.1,
        "conversion_trend": "falling",
        "demand_direction": "falling",
        "buyer_class_mix": {"Top Tier": 15, "Roadster Tier": 24, "Practical Tier": 25, "Indian Loyalists": 16, "Anything Goes": 20},
        "competitor_gaps": {"pricing_gap": 52, "sentiment_failure": 51, "variant_mismatch": 47, "service_hole": 39},
    },
    "Indore": {
        "state_id": "INMP",
        "hub": "Central India Hub",
        "nearby_markets": ["Bhopal", "Gwalior", "Jabalpur", "Ujjain", "Ratlam", "Sagar", "Raipur Belt", "Bilaspur Belt", "Durg Belt"],
        "monthly_inquiries": 740,
        "wholesale_dispatch": 260,
        "sell_through": 57,
        "inquiry_to_booking": 7.5,
        "conversion_trend": "falling",
        "demand_direction": "falling",
        "buyer_class_mix": {"Top Tier": 11, "Roadster Tier": 20, "Practical Tier": 31, "Indian Loyalists": 19, "Anything Goes": 19},
        "competitor_gaps": {"pricing_gap": 49, "sentiment_failure": 42, "variant_mismatch": 46, "service_hole": 37},
    },
    "Surat": {
        "state_id": "INGJ",
        "hub": "Gujarat Market Hub",
        "nearby_markets": ["Vadodara", "Rajkot", "Ahmedabad Belt", "Bhavnagar", "Jamnagar", "Anand", "Vapi", "Bharuch", "Gandhinagar Belt"],
        "monthly_inquiries": 820,
        "wholesale_dispatch": 250,
        "sell_through": 67,
        "inquiry_to_booking": 9.2,
        "conversion_trend": "rising",
        "demand_direction": "rising",
        "buyer_class_mix": {"Top Tier": 18, "Roadster Tier": 16, "Practical Tier": 28, "Indian Loyalists": 12, "Anything Goes": 26},
        "competitor_gaps": {"pricing_gap": 70, "sentiment_failure": 54, "variant_mismatch": 60, "service_hole": 43},
    },
    "Coimbatore": {
        "state_id": "INTN",
        "hub": "Tamil Nadu Cluster Hub",
        "nearby_markets": ["Salem", "Madurai", "Trichy", "Erode", "Tirunelveli", "Vellore", "Chennai Belt", "Pondicherry Belt", "Tanjore Belt"],
        "monthly_inquiries": 690,
        "wholesale_dispatch": 220,
        "sell_through": 70,
        "inquiry_to_booking": 9.4,
        "conversion_trend": "flat",
        "demand_direction": "rising",
        "buyer_class_mix": {"Top Tier": 16, "Roadster Tier": 14, "Practical Tier": 30, "Indian Loyalists": 13, "Anything Goes": 27},
        "competitor_gaps": {"pricing_gap": 61, "sentiment_failure": 58, "variant_mismatch": 65, "service_hole": 52},
    },
    "Kochi": {
        "state_id": "INKL",
        "hub": "Kerala Coastal Hub",
        "nearby_markets": ["Thiruvananthapuram", "Kozhikode", "Thrissur", "Kannur", "Kottayam", "Alappuzha", "Palakkad", "Malappuram", "Ernakulam Belt"],
        "monthly_inquiries": 640,
        "wholesale_dispatch": 205,
        "sell_through": 66,
        "inquiry_to_booking": 8.9,
        "conversion_trend": "flat",
        "demand_direction": "flat",
        "buyer_class_mix": {"Top Tier": 17, "Roadster Tier": 12, "Practical Tier": 29, "Indian Loyalists": 14, "Anything Goes": 28},
        "competitor_gaps": {"pricing_gap": 55, "sentiment_failure": 62, "variant_mismatch": 64, "service_hole": 50},
    },
    "Lucknow": {
        "state_id": "INUP",
        "hub": "North Plains Hub",
        "nearby_markets": ["Kanpur", "Varanasi", "Prayagraj", "Agra", "Bareilly", "Gorakhpur", "Meerut Belt", "Aligarh Belt", "Moradabad Belt"],
        "monthly_inquiries": 770,
        "wholesale_dispatch": 265,
        "sell_through": 59,
        "inquiry_to_booking": 7.8,
        "conversion_trend": "falling",
        "demand_direction": "falling",
        "buyer_class_mix": {"Top Tier": 12, "Roadster Tier": 23, "Practical Tier": 27, "Indian Loyalists": 18, "Anything Goes": 20},
        "competitor_gaps": {"pricing_gap": 53, "sentiment_failure": 47, "variant_mismatch": 49, "service_hole": 40},
    },
    "Chandigarh": {
        "state_id": "INPB",
        "hub": "North Frontier Hub",
        "nearby_markets": ["Ludhiana", "Amritsar", "Jalandhar", "Patiala", "Mohali", "Shimla Belt", "Jammu Belt", "Pathankot Belt", "Dehradun Belt"],
        "monthly_inquiries": 900,
        "wholesale_dispatch": 295,
        "sell_through": 73,
        "inquiry_to_booking": 10.3,
        "conversion_trend": "rising",
        "demand_direction": "rising",
        "buyer_class_mix": {"Top Tier": 20, "Roadster Tier": 30, "Practical Tier": 19, "Indian Loyalists": 10, "Anything Goes": 21},
        "competitor_gaps": {"pricing_gap": 57, "sentiment_failure": 63, "variant_mismatch": 68, "service_hole": 44},
    },
}

VEHICLE_CATALOG = [
    {"name": "Jeep Compass Limited", "brand": "Jeep", "base_fit": 78, "price_window": "Rs 48k-56k/month", "buyer_weights": {"Top Tier": 10, "Roadster Tier": 4}},
    {"name": "Jeep Compass Sport", "brand": "Jeep", "base_fit": 70, "price_window": "Rs 38k-45k/month", "buyer_weights": {"Roadster Tier": 8, "Top Tier": 3}},
    {"name": "Citroen Aircross Max AT", "brand": "Citroen", "base_fit": 72, "price_window": "Rs 31k-39k/month", "buyer_weights": {"Practical Tier": 10, "Anything Goes": 4}},
    {"name": "Citroen Basalt Turbo Max", "brand": "Citroen", "base_fit": 68, "price_window": "Rs 24k-29k/month", "buyer_weights": {"Anything Goes": 8, "Practical Tier": 4}},
    {"name": "Citroen C3 Turbo Shine", "brand": "Citroen", "base_fit": 66, "price_window": "Rs 18k-23k/month", "buyer_weights": {"Practical Tier": 5, "Indian Loyalists": 5}},
    {"name": "Citroen C3 Petrol Feel", "brand": "Citroen", "base_fit": 60, "price_window": "Rs 13k-18k/month", "buyer_weights": {"Indian Loyalists": 8, "Anything Goes": 3}},
]

GAP_LABELS = {
    "pricing_gap": "Competitor pricing ladder leaves EMI white space",
    "sentiment_failure": "Owner sentiment dip on after-sales consistency",
    "variant_mismatch": "Trim and feature mix gap in hot demand band",
    "service_hole": "Service footprint gap in key catchment",
}

TREND_POINTS = {"rising": 10, "flat": 0, "falling": -10}


@dataclass(frozen=True)
class MarketDescriptor:
    name: str
    anchor_region: str
    state_id: str
    hub: str
    market_tier: str
    coverage_rank: int


def stable_seed(value: str) -> int:
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()
    return int(digest[:12], 16)


def clamp(value: float, low: int = 0, high: int = 100) -> int:
    return int(max(low, min(high, round(value))))


def normalize_mix(raw_mix):
    total = sum(max(1, value) for value in raw_mix.values())
    items = list(raw_mix.items())
    normalized = {}
    running_total = 0
    for index, (key, value) in enumerate(items):
        if index == len(items) - 1:
            normalized[key] = 100 - running_total
            break
        share = max(1, round((max(1, value) / total) * 100))
        normalized[key] = share
        running_total += share
    return normalized


def build_market_descriptors():
    descriptors = []
    for anchor_region, profile in BASE_REGION_PROFILES.items():
        descriptors.append(MarketDescriptor(anchor_region, anchor_region, profile["state_id"], profile["hub"], "primary", 1))
        for index, market_name in enumerate(profile["nearby_markets"], start=2):
            descriptors.append(MarketDescriptor(f"{anchor_region} - {market_name}", anchor_region, profile["state_id"], profile["hub"], "satellite", index))
    return descriptors


def trend_offset(rank):
    if rank <= 3:
        return 6
    if rank <= 6:
        return 0
    return -5


def choose_variant_candidates(profile, descriptor):
    lead_buyer = max(profile["buyer_class_mix"], key=profile["buyer_class_mix"].get)
    candidates = []
    tier_bonus = 4 if descriptor.market_tier == "primary" else -2
    for vehicle in VEHICLE_CATALOG:
        fit = vehicle["base_fit"] + vehicle["buyer_weights"].get(lead_buyer, 0)
        fit += 5 if profile["demand_direction"] == "rising" and vehicle["brand"] == "Citroen" else 0
        fit += 4 if profile["sell_through"] >= 72 and vehicle["brand"] == "Jeep" else 0
        fit += tier_bonus
        candidates.append({"name": vehicle["name"], "emi_window": vehicle["price_window"], "fit": clamp(fit, 42, 92)})
    return sorted(candidates, key=lambda item: item["fit"], reverse=True)[:4]


def synthesize_market_profile(descriptor: MarketDescriptor):
    base = BASE_REGION_PROFILES[descriptor.anchor_region]
    rng = Random(stable_seed(descriptor.name))
    scale = 1.0 if descriptor.market_tier == "primary" else max(0.38, 0.92 - (descriptor.coverage_rank * 0.06))
    monthly_inquiries = int(round(base["monthly_inquiries"] * scale * rng.uniform(0.88, 1.12)))
    wholesale_dispatch = int(round(base["wholesale_dispatch"] * scale * rng.uniform(0.84, 1.10)))
    sell_through = clamp(base["sell_through"] + rng.randint(-7, 7) + trend_offset(descriptor.coverage_rank), 46, 89)
    inquiry_to_booking = round(max(5.2, base["inquiry_to_booking"] + rng.uniform(-1.4, 1.6) + (0.35 if descriptor.market_tier == "primary" else -0.2)), 1)

    buyer_mix = normalize_mix({buyer_class: max(4, value + rng.randint(-5, 5)) for buyer_class, value in base["buyer_class_mix"].items()})
    gap_mix = {gap_name: clamp(value + rng.randint(-8, 10) + (3 if descriptor.coverage_rank >= 6 else 0), 28, 84) for gap_name, value in base["competitor_gaps"].items()}

    demand_direction = base["demand_direction"]
    conversion_trend = base["conversion_trend"]
    if descriptor.market_tier == "satellite" and descriptor.coverage_rank >= 7 and demand_direction == "rising":
        demand_direction = "flat"
    if descriptor.market_tier == "satellite" and descriptor.coverage_rank >= 8 and conversion_trend == "rising":
        conversion_trend = "flat"

    return {
        "monthly_inquiries": monthly_inquiries,
        "wholesale_dispatch": wholesale_dispatch,
        "sell_through": sell_through,
        "inquiry_to_booking": inquiry_to_booking,
        "conversion_trend": conversion_trend,
        "demand_direction": demand_direction,
        "buyer_class_mix": buyer_mix,
        "competitor_gaps": gap_mix,
        "variant_candidates": choose_variant_candidates({"buyer_class_mix": buyer_mix, "demand_direction": demand_direction, "sell_through": sell_through}, descriptor),
    }


def classify_action(confidence_score, best_fit_score, demand_direction):
    if best_fit_score < 55 or (demand_direction == "falling" and confidence_score < 60):
        return "Redirect"
    if confidence_score >= 72:
        return "Dispatch"
    return "Hold"


def status_color(action):
    return {"Dispatch": "green", "Hold": "amber", "Redirect": "red"}[action]


def decide_region(descriptor: MarketDescriptor, details):
    dominant_class = max(details["buyer_class_mix"], key=details["buyer_class_mix"].get)
    best_variant = sorted(details["variant_candidates"], key=lambda item: item["fit"], reverse=True)[0]
    top_gap_key = max(details["competitor_gaps"], key=details["competitor_gaps"].get)
    sell_through_score = details["sell_through"]
    conversion_score = clamp(details["inquiry_to_booking"] * 7.5)
    trend_score = 50 + TREND_POINTS[details["conversion_trend"]]
    demand_score = round(0.45 * sell_through_score + 0.35 * conversion_score + 0.20 * trend_score)
    competition_score = round(sum(details["competitor_gaps"].values()) / len(details["competitor_gaps"]))
    fit_score = best_variant["fit"]
    confidence_score = round(0.42 * demand_score + 0.30 * competition_score + 0.28 * fit_score)
    action = classify_action(confidence_score, fit_score, details["demand_direction"])
    raw_volume = details["monthly_inquiries"] * (details["inquiry_to_booking"] / 100) * 0.52
    multiplier = {"Dispatch": 1.12, "Hold": 0.82, "Redirect": 0.55}[action]
    recommended_volume = int(round((raw_volume * multiplier) / 5) * 5)
    rationale = (
        f"{descriptor.market_tier.title()} market coverage shows {details['demand_direction']} demand and "
        f"{GAP_LABELS[top_gap_key].lower()}, so {best_variant['name']} should receive a controlled allocation."
    )
    return {
        "region": descriptor.name,
        "anchor_region": descriptor.anchor_region,
        "state_id": descriptor.state_id,
        "hub": descriptor.hub,
        "market_tier": descriptor.market_tier,
        "coverage_rank": descriptor.coverage_rank,
        "dominant_buyer_class": dominant_class,
        "recommended_variant": best_variant["name"],
        "recommended_volume": recommended_volume,
        "price_window": best_variant["emi_window"],
        "confidence_score": confidence_score,
        "top_competitive_gap": GAP_LABELS[top_gap_key],
        "dispatch_rationale": rationale,
        "action": action,
        "color": status_color(action),
        "scores": {"demand": demand_score, "competition": competition_score, "fit": fit_score},
        "signals": {
            "monthly_inquiries": details["monthly_inquiries"],
            "wholesale_dispatch": details["wholesale_dispatch"],
            "sell_through": details["sell_through"],
            "inquiry_to_booking": details["inquiry_to_booking"],
            "conversion_trend": details["conversion_trend"],
            "demand_direction": details["demand_direction"],
        },
        "buyer_class_mix": details["buyer_class_mix"],
        "competitor_gaps": details["competitor_gaps"],
        "variant_candidates": details["variant_candidates"],
    }


def build_region_payload():
    regions = [decide_region(descriptor, synthesize_market_profile(descriptor)) for descriptor in build_market_descriptors()]
    return sorted(regions, key=lambda item: (item["confidence_score"], item["recommended_volume"]), reverse=True)


def build_dashboard_regions(regions, limit=12):
    return sorted([region for region in regions if region["market_tier"] == "primary"], key=lambda item: item["coverage_rank"])[:limit]


def build_resource_inventory(regions):
    resources = []
    for region in regions:
        tier_scale = 1.0 if region["market_tier"] == "primary" else 0.55
        for index, candidate in enumerate(region["variant_candidates"][:3], start=1):
            rng = Random(stable_seed(f"{region['region']}::{candidate['name']}"))
            suggested_units = max(5, int(round(region["recommended_volume"] * (0.55 - ((index - 1) * 0.12)) * tier_scale / 5) * 5))
            resources.append(
                {
                    "resource_id": f"RS-{stable_seed(region['region'] + candidate['name']) % 100000:05d}",
                    "region": region["region"],
                    "anchor_region": region["anchor_region"],
                    "hub": region["hub"],
                    "market_tier": region["market_tier"],
                    "variant": candidate["name"],
                    "brand": candidate["name"].split()[0],
                    "allocation_action": region["action"],
                    "suggested_units": suggested_units,
                    "readiness_score": clamp(region["confidence_score"] + rng.randint(-6, 8), 35, 97),
                    "eta_hours": max(8, 12 + (region["coverage_rank"] * 4) + rng.randint(0, 18)),
                    "dealer_cluster": f"{region['anchor_region']} Cluster {index}",
                    "allocation_status": "Ready" if region["action"] == "Dispatch" else ("Review" if region["action"] == "Hold" else "Defer"),
                }
            )
    return sorted(resources, key=lambda item: (item["readiness_score"], item["suggested_units"]), reverse=True)


def build_analytics_payload(regions, resources, table_limit=30):
    actions = {"Dispatch": 0, "Hold": 0, "Redirect": 0}
    demand_directions = {"rising": 0, "flat": 0, "falling": 0}
    buyer_class_leaderboard = {}
    gap_heatmap = []
    for region in regions:
        actions[region["action"]] += 1
        demand_directions[region["signals"]["demand_direction"]] += 1
        buyer = region["dominant_buyer_class"]
        buyer_class_leaderboard[buyer] = buyer_class_leaderboard.get(buyer, 0) + 1
        gap_heatmap.append(
            {
                "region": region["region"],
                "pricing_gap": region["competitor_gaps"]["pricing_gap"],
                "sentiment_failure": region["competitor_gaps"]["sentiment_failure"],
                "variant_mismatch": region["competitor_gaps"]["variant_mismatch"],
                "service_hole": region["competitor_gaps"]["service_hole"],
            }
        )

    confidence_chart_rows = regions[:20]
    return {
        "total_regions": len(regions),
        "dashboard_regions": len([region for region in regions if region["market_tier"] == "primary"]),
        "total_resources": len(resources),
        "ready_resources": len([resource for resource in resources if resource["allocation_status"] == "Ready"]),
        "total_recommended_units": sum(item["recommended_volume"] for item in regions),
        "average_confidence": round(sum(item["confidence_score"] for item in regions) / len(regions), 1),
        "average_sell_through": round(sum(item["signals"]["sell_through"] for item in regions) / len(regions), 1),
        "average_gap_intensity": round(sum(sum(region["competitor_gaps"].values()) / 4 for region in regions) / len(regions), 1),
        "actions": actions,
        "demand_directions": demand_directions,
        "buyer_class_leaderboard": buyer_class_leaderboard,
        "top_opportunities": [region for region in regions if region["action"] == "Dispatch"][:8],
        "gap_heatmap": gap_heatmap[:table_limit],
        "display_regions": regions[:table_limit],
        "resource_rows": resources[:table_limit],
        "confidence_series": [item["confidence_score"] for item in confidence_chart_rows],
        "region_names": [item["region"] for item in confidence_chart_rows],
    }
