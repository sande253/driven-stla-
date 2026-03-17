from datetime import datetime

from flask import Flask, jsonify, render_template


app = Flask(__name__)


REGION_DATA = {
    "Delhi NCR": {
        "monthly_inquiries": 1680,
        "wholesale_dispatch": 470,
        "sell_through": 78,
        "inquiry_to_booking": 11.2,
        "conversion_trend": "rising",
        "demand_direction": "rising",
        "buyer_class_mix": {
            "Top Tier": 38,
            "Roadster Tier": 22,
            "Practical Tier": 17,
            "Indian Loyalists": 8,
            "Anything Goes": 15,
        },
        "competitor_gaps": {
            "pricing_gap": 68,
            "sentiment_failure": 72,
            "variant_mismatch": 57,
            "service_hole": 34,
        },
        "variant_candidates": [
            {"name": "Jeep Compass Limited", "emi_window": "Rs 48k-56k/month", "fit": 86},
            {"name": "Citroen Aircross Max AT", "emi_window": "Rs 32k-39k/month", "fit": 66},
            {"name": "Citroen C3 Turbo Shine", "emi_window": "Rs 19k-24k/month", "fit": 58},
        ],
    },
    "Mumbai": {
        "monthly_inquiries": 1510,
        "wholesale_dispatch": 425,
        "sell_through": 74,
        "inquiry_to_booking": 10.5,
        "conversion_trend": "flat",
        "demand_direction": "flat",
        "buyer_class_mix": {
            "Top Tier": 34,
            "Roadster Tier": 16,
            "Practical Tier": 20,
            "Indian Loyalists": 7,
            "Anything Goes": 23,
        },
        "competitor_gaps": {
            "pricing_gap": 64,
            "sentiment_failure": 61,
            "variant_mismatch": 53,
            "service_hole": 42,
        },
        "variant_candidates": [
            {"name": "Jeep Compass Limited", "emi_window": "Rs 49k-58k/month", "fit": 79},
            {"name": "Citroen C3 Turbo Shine", "emi_window": "Rs 19k-24k/month", "fit": 69},
            {"name": "Citroen C3 Petrol Feel", "emi_window": "Rs 14k-18k/month", "fit": 62},
        ],
    },
    "Bangalore": {
        "monthly_inquiries": 1440,
        "wholesale_dispatch": 405,
        "sell_through": 81,
        "inquiry_to_booking": 12.3,
        "conversion_trend": "rising",
        "demand_direction": "rising",
        "buyer_class_mix": {
            "Top Tier": 29,
            "Roadster Tier": 14,
            "Practical Tier": 26,
            "Indian Loyalists": 9,
            "Anything Goes": 22,
        },
        "competitor_gaps": {
            "pricing_gap": 58,
            "sentiment_failure": 66,
            "variant_mismatch": 62,
            "service_hole": 46,
        },
        "variant_candidates": [
            {"name": "Citroen Aircross Max AT", "emi_window": "Rs 33k-40k/month", "fit": 82},
            {"name": "Jeep Compass Sport", "emi_window": "Rs 39k-45k/month", "fit": 73},
            {"name": "Citroen C3 Turbo Shine", "emi_window": "Rs 19k-24k/month", "fit": 67},
        ],
    },
    "Hyderabad": {
        "monthly_inquiries": 1220,
        "wholesale_dispatch": 355,
        "sell_through": 69,
        "inquiry_to_booking": 9.8,
        "conversion_trend": "flat",
        "demand_direction": "flat",
        "buyer_class_mix": {
            "Top Tier": 24,
            "Roadster Tier": 15,
            "Practical Tier": 29,
            "Indian Loyalists": 10,
            "Anything Goes": 22,
        },
        "competitor_gaps": {
            "pricing_gap": 62,
            "sentiment_failure": 59,
            "variant_mismatch": 67,
            "service_hole": 48,
        },
        "variant_candidates": [
            {"name": "Citroen Aircross Max AT", "emi_window": "Rs 31k-37k/month", "fit": 76},
            {"name": "Citroen C3 Turbo Shine", "emi_window": "Rs 18k-23k/month", "fit": 74},
            {"name": "Jeep Compass Sport", "emi_window": "Rs 38k-44k/month", "fit": 62},
        ],
    },
    "Pune": {
        "monthly_inquiries": 980,
        "wholesale_dispatch": 300,
        "sell_through": 72,
        "inquiry_to_booking": 10.1,
        "conversion_trend": "rising",
        "demand_direction": "rising",
        "buyer_class_mix": {
            "Top Tier": 22,
            "Roadster Tier": 17,
            "Practical Tier": 27,
            "Indian Loyalists": 11,
            "Anything Goes": 23,
        },
        "competitor_gaps": {
            "pricing_gap": 65,
            "sentiment_failure": 56,
            "variant_mismatch": 63,
            "service_hole": 45,
        },
        "variant_candidates": [
            {"name": "Citroen C3 Turbo Shine", "emi_window": "Rs 18k-23k/month", "fit": 80},
            {"name": "Citroen Aircross Max AT", "emi_window": "Rs 31k-37k/month", "fit": 71},
            {"name": "Jeep Compass Sport", "emi_window": "Rs 38k-44k/month", "fit": 58},
        ],
    },
    "Jaipur": {
        "monthly_inquiries": 860,
        "wholesale_dispatch": 290,
        "sell_through": 61,
        "inquiry_to_booking": 8.1,
        "conversion_trend": "falling",
        "demand_direction": "falling",
        "buyer_class_mix": {
            "Top Tier": 15,
            "Roadster Tier": 24,
            "Practical Tier": 25,
            "Indian Loyalists": 16,
            "Anything Goes": 20,
        },
        "competitor_gaps": {
            "pricing_gap": 52,
            "sentiment_failure": 51,
            "variant_mismatch": 47,
            "service_hole": 39,
        },
        "variant_candidates": [
            {"name": "Jeep Compass Sport", "emi_window": "Rs 37k-43k/month", "fit": 64},
            {"name": "Citroen C3 Petrol Feel", "emi_window": "Rs 14k-18k/month", "fit": 59},
            {"name": "Citroen C3 Turbo Shine", "emi_window": "Rs 18k-22k/month", "fit": 57},
        ],
    },
    "Indore": {
        "monthly_inquiries": 740,
        "wholesale_dispatch": 260,
        "sell_through": 57,
        "inquiry_to_booking": 7.5,
        "conversion_trend": "falling",
        "demand_direction": "falling",
        "buyer_class_mix": {
            "Top Tier": 11,
            "Roadster Tier": 20,
            "Practical Tier": 31,
            "Indian Loyalists": 19,
            "Anything Goes": 19,
        },
        "competitor_gaps": {
            "pricing_gap": 49,
            "sentiment_failure": 42,
            "variant_mismatch": 46,
            "service_hole": 37,
        },
        "variant_candidates": [
            {"name": "Citroen C3 Petrol Feel", "emi_window": "Rs 13k-17k/month", "fit": 63},
            {"name": "Citroen C3 Turbo Shine", "emi_window": "Rs 18k-22k/month", "fit": 60},
            {"name": "Jeep Compass Sport", "emi_window": "Rs 37k-43k/month", "fit": 43},
        ],
    },
    "Surat": {
        "monthly_inquiries": 820,
        "wholesale_dispatch": 250,
        "sell_through": 67,
        "inquiry_to_booking": 9.2,
        "conversion_trend": "rising",
        "demand_direction": "rising",
        "buyer_class_mix": {
            "Top Tier": 18,
            "Roadster Tier": 16,
            "Practical Tier": 28,
            "Indian Loyalists": 12,
            "Anything Goes": 26,
        },
        "competitor_gaps": {
            "pricing_gap": 70,
            "sentiment_failure": 54,
            "variant_mismatch": 60,
            "service_hole": 43,
        },
        "variant_candidates": [
            {"name": "Citroen C3 Turbo Shine", "emi_window": "Rs 18k-23k/month", "fit": 78},
            {"name": "Citroen Aircross Max AT", "emi_window": "Rs 31k-37k/month", "fit": 69},
            {"name": "Jeep Compass Sport", "emi_window": "Rs 38k-44k/month", "fit": 56},
        ],
    },
    "Coimbatore": {
        "monthly_inquiries": 690,
        "wholesale_dispatch": 220,
        "sell_through": 70,
        "inquiry_to_booking": 9.4,
        "conversion_trend": "flat",
        "demand_direction": "rising",
        "buyer_class_mix": {
            "Top Tier": 16,
            "Roadster Tier": 14,
            "Practical Tier": 30,
            "Indian Loyalists": 13,
            "Anything Goes": 27,
        },
        "competitor_gaps": {
            "pricing_gap": 61,
            "sentiment_failure": 58,
            "variant_mismatch": 65,
            "service_hole": 52,
        },
        "variant_candidates": [
            {"name": "Citroen Aircross Max AT", "emi_window": "Rs 30k-36k/month", "fit": 75},
            {"name": "Citroen C3 Turbo Shine", "emi_window": "Rs 18k-22k/month", "fit": 73},
            {"name": "Jeep Compass Sport", "emi_window": "Rs 37k-43k/month", "fit": 52},
        ],
    },
    "Kochi": {
        "monthly_inquiries": 640,
        "wholesale_dispatch": 205,
        "sell_through": 66,
        "inquiry_to_booking": 8.9,
        "conversion_trend": "flat",
        "demand_direction": "flat",
        "buyer_class_mix": {
            "Top Tier": 17,
            "Roadster Tier": 12,
            "Practical Tier": 29,
            "Indian Loyalists": 14,
            "Anything Goes": 28,
        },
        "competitor_gaps": {
            "pricing_gap": 55,
            "sentiment_failure": 62,
            "variant_mismatch": 64,
            "service_hole": 50,
        },
        "variant_candidates": [
            {"name": "Citroen Aircross Max AT", "emi_window": "Rs 30k-36k/month", "fit": 74},
            {"name": "Citroen C3 Turbo Shine", "emi_window": "Rs 18k-22k/month", "fit": 71},
            {"name": "Jeep Compass Sport", "emi_window": "Rs 37k-43k/month", "fit": 50},
        ],
    },
    "Lucknow": {
        "monthly_inquiries": 770,
        "wholesale_dispatch": 265,
        "sell_through": 59,
        "inquiry_to_booking": 7.8,
        "conversion_trend": "falling",
        "demand_direction": "falling",
        "buyer_class_mix": {
            "Top Tier": 12,
            "Roadster Tier": 23,
            "Practical Tier": 27,
            "Indian Loyalists": 18,
            "Anything Goes": 20,
        },
        "competitor_gaps": {
            "pricing_gap": 53,
            "sentiment_failure": 47,
            "variant_mismatch": 49,
            "service_hole": 40,
        },
        "variant_candidates": [
            {"name": "Jeep Compass Sport", "emi_window": "Rs 37k-43k/month", "fit": 61},
            {"name": "Citroen C3 Petrol Feel", "emi_window": "Rs 13k-17k/month", "fit": 58},
            {"name": "Citroen C3 Turbo Shine", "emi_window": "Rs 18k-22k/month", "fit": 56},
        ],
    },
    "Chandigarh": {
        "monthly_inquiries": 900,
        "wholesale_dispatch": 295,
        "sell_through": 73,
        "inquiry_to_booking": 10.3,
        "conversion_trend": "rising",
        "demand_direction": "rising",
        "buyer_class_mix": {
            "Top Tier": 20,
            "Roadster Tier": 30,
            "Practical Tier": 19,
            "Indian Loyalists": 10,
            "Anything Goes": 21,
        },
        "competitor_gaps": {
            "pricing_gap": 57,
            "sentiment_failure": 63,
            "variant_mismatch": 68,
            "service_hole": 44,
        },
        "variant_candidates": [
            {"name": "Jeep Compass Sport", "emi_window": "Rs 39k-46k/month", "fit": 84},
            {"name": "Jeep Compass Limited", "emi_window": "Rs 49k-58k/month", "fit": 76},
            {"name": "Citroen Aircross Max AT", "emi_window": "Rs 31k-37k/month", "fit": 60},
        ],
    },
}


GAP_LABELS = {
    "pricing_gap": "Competitor pricing ladder leaves EMI white space",
    "sentiment_failure": "Owner sentiment dip on after-sales consistency",
    "variant_mismatch": "Trim and feature mix gap in hot demand band",
    "service_hole": "Service footprint gap in key catchment",
}

TREND_POINTS = {"rising": 10, "flat": 0, "falling": -10}


def clamp(value, low=0, high=100):
    return max(low, min(high, value))


def classify_action(confidence_score, best_fit_score, demand_direction):
    if best_fit_score < 55 or demand_direction == "falling" and confidence_score < 60:
        return "Redirect"
    if confidence_score >= 72:
        return "Dispatch"
    return "Hold"


def status_color(action):
    return {"Dispatch": "green", "Hold": "amber", "Redirect": "red"}[action]


def decide_region(region_name, details):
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
        f"{dominant_class} demand is {details['demand_direction']} and {GAP_LABELS[top_gap_key].lower()}, "
        f"so {best_variant['name']} can convert with controlled allocation."
    )

    return {
        "region": region_name,
        "dominant_buyer_class": dominant_class,
        "recommended_variant": best_variant["name"],
        "recommended_volume": recommended_volume,
        "price_window": best_variant["emi_window"],
        "confidence_score": confidence_score,
        "top_competitive_gap": GAP_LABELS[top_gap_key],
        "dispatch_rationale": rationale,
        "action": action,
        "color": status_color(action),
        "scores": {
            "demand": demand_score,
            "competition": competition_score,
            "fit": fit_score,
        },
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
    }


def build_region_payload():
    regions = [decide_region(name, details) for name, details in REGION_DATA.items()]
    return sorted(regions, key=lambda item: item["confidence_score"], reverse=True)


def build_analytics_payload(regions):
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

    avg_gap_intensity = round(
        sum(sum(region["competitor_gaps"].values()) / 4 for region in regions) / len(regions), 1
    )
    top_opportunities = sorted(
        [region for region in regions if region["action"] == "Dispatch"],
        key=lambda item: (item["confidence_score"], item["recommended_volume"]),
        reverse=True,
    )[:4]

    return {
        "total_regions": len(regions),
        "total_recommended_units": sum(item["recommended_volume"] for item in regions),
        "average_confidence": round(sum(item["confidence_score"] for item in regions) / len(regions), 1),
        "average_sell_through": round(sum(item["signals"]["sell_through"] for item in regions) / len(regions), 1),
        "average_gap_intensity": avg_gap_intensity,
        "actions": actions,
        "demand_directions": demand_directions,
        "buyer_class_leaderboard": buyer_class_leaderboard,
        "top_opportunities": top_opportunities,
        "gap_heatmap": gap_heatmap,
        "confidence_series": [item["confidence_score"] for item in regions],
        "region_names": [item["region"] for item in regions],
    }


@app.route("/")
def dashboard():
    regions = build_region_payload()
    return render_template(
        "dashboard.html",
        regions=regions,
        updated_at=datetime.now().strftime("%d %b %Y %H:%M"),
    )


@app.route("/analytics")
def analytics():
    regions = build_region_payload()
    analytics_payload = build_analytics_payload(regions)
    return render_template(
        "analytics.html",
        regions=regions,
        analytics=analytics_payload,
        updated_at=datetime.now().strftime("%d %b %Y %H:%M"),
    )


@app.route("/api/regions")
def api_regions():
    regions = build_region_payload()
    return jsonify(regions)


if __name__ == "__main__":
    app.run(debug=True)
