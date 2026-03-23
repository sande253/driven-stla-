from datetime import datetime, timezone
from functools import lru_cache

from flask import Flask, jsonify, render_template, request

from config import get_config
from driven_data import build_analytics_payload, build_dashboard_regions, build_region_payload, build_resource_inventory


@lru_cache(maxsize=1)
def get_data_bundle():
    regions = build_region_payload()
    resources = build_resource_inventory(regions)
    return {"regions": regions, "resources": resources}


def current_timestamp():
    return datetime.now(timezone.utc).strftime("%d %b %Y %H:%M UTC")


def parse_limit(default_limit, max_limit):
    raw_limit = request.args.get("limit")
    if not raw_limit:
        return default_limit
    try:
        return max(1, min(int(raw_limit), max_limit))
    except ValueError:
        return default_limit


def create_app():
    app = Flask(__name__)
    app.config.from_object(get_config())

    @app.after_request
    def apply_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        if request.path.startswith("/api/") or request.path == "/healthz":
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/")
    def dashboard():
        bundle = get_data_bundle()
        dashboard_regions = build_dashboard_regions(bundle["regions"], app.config["DASHBOARD_REGION_LIMIT"])
        analytics = build_analytics_payload(bundle["regions"], bundle["resources"], app.config["ANALYTICS_TABLE_LIMIT"])
        return render_template(
            "dashboard.html",
            regions=dashboard_regions,
            resource_summary=analytics,
            updated_at=current_timestamp(),
        )

    @app.get("/v2")
    def dashboard_v2():
        bundle = get_data_bundle()
        dashboard_regions = build_dashboard_regions(bundle["regions"], app.config["DASHBOARD_REGION_LIMIT"])
        analytics = build_analytics_payload(bundle["regions"], bundle["resources"], app.config["ANALYTICS_TABLE_LIMIT"])
        return render_template(
            "dashboard.html",
            regions=dashboard_regions,
            resource_summary=analytics,
            updated_at=current_timestamp(),
        )

    @app.get("/analytics")
    def analytics():
        bundle = get_data_bundle()
        analytics_payload = build_analytics_payload(bundle["regions"], bundle["resources"], app.config["ANALYTICS_TABLE_LIMIT"])
        return render_template(
            "analytics.html",
            regions=analytics_payload["display_regions"],
            analytics=analytics_payload,
            updated_at=current_timestamp(),
        )

    @app.get("/api/regions")
    def api_regions():
        bundle = get_data_bundle()
        regions = bundle["regions"]
        action = request.args.get("action")
        query = request.args.get("q", "").strip().lower()
        scope = request.args.get("scope", "all")
        if action:
            regions = [region for region in regions if region["action"].lower() == action.lower()]
        if query:
            regions = [region for region in regions if query in region["region"].lower() or query in region["anchor_region"].lower()]
        if scope == "dashboard":
            regions = build_dashboard_regions(regions, app.config["DASHBOARD_REGION_LIMIT"])
        limit = parse_limit(app.config["API_DEFAULT_LIMIT"], app.config["API_MAX_LIMIT"])
        return jsonify(regions[:limit])

    @app.get("/api/resources")
    def api_resources():
        bundle = get_data_bundle()
        resources = bundle["resources"]
        status = request.args.get("status")
        query = request.args.get("q", "").strip().lower()
        if status:
            resources = [resource for resource in resources if resource["allocation_status"].lower() == status.lower()]
        if query:
            resources = [
                resource
                for resource in resources
                if query in resource["region"].lower() or query in resource["variant"].lower() or query in resource["hub"].lower()
            ]
        limit = parse_limit(app.config["API_DEFAULT_LIMIT"], app.config["API_MAX_LIMIT"])
        return jsonify(resources[:limit])

    @app.get("/healthz")
    def healthz():
        bundle = get_data_bundle()
        return jsonify(
            {
                "status": "ok",
                "environment": app.config["ENV_NAME"],
                "regions": len(bundle["regions"]),
                "resources": len(bundle["resources"]),
                "timestamp": current_timestamp(),
            }
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host=app.config["DEFAULT_HOST"], port=app.config["DEFAULT_PORT"], debug=app.config["DEBUG"])
