function toTitle(text) {
    return text.charAt(0).toUpperCase() + text.slice(1);
}

// Map city → SVG state id — Simplemaps in.svg uses INXX (no hyphen) format
const cityStateMap = {
    "Delhi NCR":  "INDL",
    "Mumbai":     "INMH",
    "Bangalore":  "INKA",
    "Hyderabad":  "INTG",
    "Pune":       "INMH",
    "Jaipur":     "INRJ",
    "Indore":     "INMP",
    "Surat":      "INGJ",
    "Coimbatore": "INTN",
    "Kochi":      "INKL",
    "Lucknow":    "INUP",
    "Chandigarh": "INPB",
};

// Colors per action
const actionColors = {
    green:  "#27c676",
    amber:  "#f3b64d",
    red:    "#ef5d5d",
};

const overlayColor = "#f6b458";
const baseStateColor = "#1e3256";
const hoverStateColor = "#2e4f80";

function computeGapIntensity(region) {
    const values = Object.values(region.competitor_gaps);
    return Math.round(values.reduce((acc, x) => acc + x, 0) / values.length);
}

// Build reverse lookup: stateId → array of region objects (multiple cities can be in same state)
function buildStateLookup(regions) {
    const map = {};
    regions.forEach(region => {
        const sid = cityStateMap[region.region];
        if (!sid) return;
        if (!map[sid]) map[sid] = [];
        map[sid].push(region);
    });
    return map;
}

// Paint all SVG state paths
function paintSVGStates(regions, overlayEnabled) {
    const stateLookup = buildStateLookup(regions);

    // Reset all paths to base color — use style.fill so it beats SVG presentation attrs
    document.querySelectorAll('#mapStage svg path').forEach(path => {
        path.style.fill = baseStateColor;
        path.style.cursor = 'default';
        path.style.transition = 'fill 0.2s ease';
        path.style.pointerEvents = 'all';
    });

    // Color states that have data
    Object.entries(stateLookup).forEach(([stateId, stateRegions]) => {
        const path = document.getElementById(stateId);
        if (!path) return;

        // If multiple cities in same state, pick the one with highest confidence
        const best = stateRegions.reduce((a, b) => a.confidence_score > b.confidence_score ? a : b);
        const color = overlayEnabled ? overlayColor : actionColors[best.color];
        path.style.fill = color;
        path.style.opacity = overlayEnabled ? '0.75' : '0.9';
        path.style.cursor = 'pointer';
        path.setAttribute('stroke', '#ffffff');
        path.setAttribute('stroke-width', '0.8');
    });
}

// Active state tracking
let activeStateId = null;

function setActiveState(stateId) {
    // Reset previous
    if (activeStateId) {
        const prev = document.getElementById(activeStateId);
        if (prev) {
            prev.setAttribute('stroke-width', '0.8');
            prev.setAttribute('stroke', '#ffffff');
        }
    }
    activeStateId = stateId;
    if (stateId) {
        const cur = document.getElementById(stateId);
        if (cur) {
            cur.setAttribute('stroke', '#7ec8f7');
            cur.setAttribute('stroke-width', '2.5');
        }
    }
}

function bindSVGInteraction(regions, overlayEnabled) {
    const stateLookup = buildStateLookup(regions);
    const tooltip = document.getElementById('mapTooltip');

    // Remove old listeners by cloning — simplest way to clear all handlers
    Object.entries(stateLookup).forEach(([stateId, stateRegions]) => {
        const path = document.getElementById(stateId);
        if (!path) return;

        const fresh = path.cloneNode(true);
        path.parentNode.replaceChild(fresh, path);

        const best = stateRegions.reduce((a, b) => a.confidence_score > b.confidence_score ? a : b);

        fresh.addEventListener('mouseenter', (e) => {
            if (stateId !== activeStateId) {
                fresh.style.opacity = '1';
                fresh.setAttribute('stroke', '#a8d4f7');
                fresh.setAttribute('stroke-width', '1.5');
            }
            const cityList = stateRegions.map(r => r.region).join(' / ');
            tooltip.innerHTML = `
                <div class="fw-semibold">${cityList}</div>
                <div class="small">${best.action} &mdash; ${best.confidence_score}/100</div>
                <div class="small text-secondary">${best.recommended_variant}</div>
            `;
            tooltip.classList.remove('d-none');
            positionTooltip(e);
        });

        fresh.addEventListener('mousemove', positionTooltip);

        fresh.addEventListener('mouseleave', () => {
            if (stateId !== activeStateId) {
                const c = overlayEnabled ? overlayColor : actionColors[best.color];
                fresh.style.fill = c;
                fresh.style.opacity = overlayEnabled ? '0.75' : '0.9';
                fresh.setAttribute('stroke', '#ffffff');
                fresh.setAttribute('stroke-width', '0.8');
            }
            tooltip.classList.add('d-none');
        });

        fresh.addEventListener('click', () => {
            setActiveState(stateId);
            paintRegion(best);
            const c = overlayEnabled ? overlayColor : actionColors[best.color];
            fresh.style.fill = c;
            fresh.style.opacity = '1';
        });
    });
}

function positionTooltip(e) {
    const tooltip = document.getElementById('mapTooltip');
    const stage = document.getElementById('mapStage');
    if (!stage) return;
    const rect = stage.getBoundingClientRect();
    let x = e.clientX - rect.left + 12;
    let y = e.clientY - rect.top + 12;
    // Keep within bounds
    if (x + 180 > rect.width) x = e.clientX - rect.left - 170;
    tooltip.style.left = x + 'px';
    tooltip.style.top  = y + 'px';
}

function paintRegion(region) {
    document.getElementById("selectedRegionTitle").textContent = `${region.region} | ${toTitle(region.signals.demand_direction)} demand`;
    document.getElementById("sellThroughValue").textContent = `${region.signals.sell_through}%`;
    document.getElementById("sellThroughBar").style.width = `${region.signals.sell_through}%`;

    const conversionScaled = Math.min(100, Math.round(region.signals.inquiry_to_booking * 7.5));
    document.getElementById("conversionValue").textContent = `${region.signals.inquiry_to_booking}% (${region.signals.conversion_trend})`;
    document.getElementById("conversionBar").style.width = `${conversionScaled}%`;

    const gapIntensity = computeGapIntensity(region);
    document.getElementById("gapValue").textContent = `${gapIntensity}/100`;
    document.getElementById("gapBar").style.width = `${gapIntensity}%`;

    const chips = document.getElementById("buyerClassChips");
    chips.innerHTML = "";
    Object.entries(region.buyer_class_mix)
        .sort((a, b) => b[1] - a[1])
        .forEach(([name, value]) => {
            const col = document.createElement("div");
            col.className = "col-6";
            col.innerHTML = `<div class="buyer-chip d-flex justify-content-between"><span>${name}</span><strong>${value}%</strong></div>`;
            chips.appendChild(col);
        });

    const panel = document.getElementById("recommendationPanel");
    panel.classList.remove("green", "amber", "red");
    panel.classList.add(region.color);

    const actionBadge = document.getElementById("actionBadge");
    actionBadge.textContent = `${region.action}`;
    actionBadge.className = `status-pill ${region.color}`;

    document.getElementById("buyerClass").textContent = region.dominant_buyer_class;
    document.getElementById("variant").textContent = region.recommended_variant;
    document.getElementById("volume").textContent = `${region.recommended_volume} units this month`;
    document.getElementById("emi").textContent = region.price_window;
    document.getElementById("confidence").textContent = `${region.confidence_score}/100`;
    document.getElementById("topGap").textContent = region.top_competitive_gap;
    document.getElementById("rationale").textContent = region.dispatch_rationale;
}

function bootDashboard() {
    const regions = window.drivenRegions || [];
    let overlayEnabled = false;

    // Wait for SVG to be in DOM (it's inline so it's immediate)
    paintSVGStates(regions, overlayEnabled);
    bindSVGInteraction(regions, overlayEnabled);

    // Style the SVG to fit the container
    const svg = document.querySelector('#mapStage svg');
    if (svg) {
        svg.setAttribute('width', '100%');
        svg.setAttribute('height', '100%');
        svg.style.display = 'block';
    }

    const toggle = document.getElementById("gapOverlayToggle");
    if (!toggle) return;
    toggle.addEventListener("change", (event) => {
        overlayEnabled = event.target.checked;
        paintSVGStates(regions, overlayEnabled);
        // Re-bind with updated overlay state
        bindSVGInteraction(regions, overlayEnabled);
        // Re-activate selected state
        if (activeStateId) setActiveState(activeStateId);
    });
}

function heatClass(value) {
    if (value >= 65) return "heat-strong";
    if (value >= 50) return "heat-mid";
    return "heat-low";
}

function renderGapHeatmap(rows) {
    const table = document.getElementById("gapHeatTableBody");
    if (!table) return;
    table.innerHTML = "";

    rows.forEach((row) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td>${row.region}</td>
            <td class="gap-cell ${heatClass(row.pricing_gap)}">${row.pricing_gap}</td>
            <td class="gap-cell ${heatClass(row.sentiment_failure)}">${row.sentiment_failure}</td>
            <td class="gap-cell ${heatClass(row.variant_mismatch)}">${row.variant_mismatch}</td>
            <td class="gap-cell ${heatClass(row.service_hole)}">${row.service_hole}</td>
        `;
        table.appendChild(tr);
    });
}

function bootAnalytics() {
    const payload = window.analyticsPayload;
    if (!payload || typeof Chart === "undefined") return;

    // Action Split — Doughnut
    new Chart(document.getElementById("actionChart"), {
        type: "doughnut",
        data: {
            labels: ["Dispatch", "Hold", "Redirect"],
            datasets: [{
                data: [payload.actions.Dispatch, payload.actions.Hold, payload.actions.Redirect],
                backgroundColor: ["#27c676", "#f3b64d", "#ef5d5d"],
                borderWidth: 2,
                borderColor: "#141f33",
            }],
        },
        options: {
            maintainAspectRatio: false,
            cutout: "62%",
            plugins: {
                legend: {
                    position: "bottom",
                    labels: { color: "#dce6fa", boxWidth: 14, padding: 14, font: { size: 12 } },
                },
                tooltip: {
                    callbacks: {
                        label: ctx => ` ${ctx.label}: ${ctx.parsed} regions`
                    }
                }
            },
        },
    });

    // Confidence by region — Horizontal Bar
    new Chart(document.getElementById("confidenceChart"), {
        type: "bar",
        data: {
            labels: payload.region_names,
            datasets: [{
                label: "Confidence Score",
                data: payload.confidence_series,
                backgroundColor: payload.region_names.map((_, i) => {
                    const score = payload.confidence_series[i];
                    if (score >= 75) return "#27c676";
                    if (score >= 55) return "#f3b64d";
                    return "#ef5d5d";
                }),
                borderRadius: 6,
                borderSkipped: false,
            }],
        },
        options: {
            indexAxis: "y",
            maintainAspectRatio: false,
            scales: {
                x: {
                    suggestedMin: 0,
                    suggestedMax: 100,
                    ticks: { color: "#dce6fa", font: { size: 10 } },
                    grid: { color: "rgba(180,198,231,0.1)" },
                },
                y: {
                    ticks: { color: "#dce6fa", font: { size: 10 } },
                    grid: { display: false },
                },
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: ctx => ` Score: ${ctx.parsed.x}/100`
                    }
                }
            },
        },
    });

    // Demand Direction — Vertical Bar
    new Chart(document.getElementById("demandDirectionChart"), {
        type: "bar",
        data: {
            labels: ["Rising ↑", "Flat →", "Falling ↓"],
            datasets: [{
                label: "Regions",
                data: [
                    payload.demand_directions.rising,
                    payload.demand_directions.flat,
                    payload.demand_directions.falling,
                ],
                backgroundColor: ["#27c676", "#f3b64d", "#ef5d5d"],
                borderRadius: 8,
                borderSkipped: false,
            }],
        },
        options: {
            maintainAspectRatio: false,
            scales: {
                y: {
                    ticks: { color: "#dce6fa", precision: 0, font: { size: 11 } },
                    grid: { color: "rgba(180,198,231,0.1)" },
                },
                x: {
                    ticks: { color: "#dce6fa", font: { size: 11 } },
                    grid: { display: false },
                },
            },
            plugins: {
                legend: { display: false },
            },
        },
    });

    // Buyer Class — Doughnut (replacing polarArea for clarity)
    new Chart(document.getElementById("buyerClassChart"), {
        type: "doughnut",
        data: {
            labels: Object.keys(payload.buyer_class_leaderboard),
            datasets: [{
                data: Object.values(payload.buyer_class_leaderboard),
                backgroundColor: ["#4b8bf5", "#27c676", "#f3b64d", "#ef5d5d", "#8f7af0"],
                borderWidth: 2,
                borderColor: "#141f33",
            }],
        },
        options: {
            maintainAspectRatio: false,
            cutout: "55%",
            plugins: {
                legend: {
                    position: "right",
                    labels: { color: "#dce6fa", boxWidth: 12, padding: 10, font: { size: 11 } },
                },
                tooltip: {
                    callbacks: {
                        label: ctx => ` ${ctx.label}: ${ctx.parsed}%`
                    }
                }
            },
        },
    });

    renderGapHeatmap(payload.gap_heatmap || []);
}

document.addEventListener("DOMContentLoaded", () => {
    if (window.pageType === "dashboard") {
        bootDashboard();
    } else if (window.pageType === "analytics") {
        bootAnalytics();
    }
});

