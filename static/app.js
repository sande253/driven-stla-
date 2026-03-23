function toTitle(text) {
    return text.charAt(0).toUpperCase() + text.slice(1);
}

const cityStateMap = {
    "Delhi NCR": "INDL",
    "Mumbai": "INMH",
    "Bangalore": "INKA",
    "Hyderabad": "INTG",
    "Pune": "INMH",
    "Jaipur": "INRJ",
    "Indore": "INMP",
    "Surat": "INGJ",
    "Coimbatore": "INTN",
    "Kochi": "INKL",
    "Lucknow": "INUP",
    "Chandigarh": "INPB",
};

const actionColors = {
    green: "#27c676",
    amber: "#f3b64d",
    red: "#ef5d5d",
};

const overlayColor = "#f6b458";
const baseStateColor = "#1e3256";
let activeStateId = null;

function computeGapIntensity(region) {
    const values = Object.values(region.competitor_gaps);
    return Math.round(values.reduce((acc, value) => acc + value, 0) / values.length);
}

function buildStateLookup(regions) {
    const lookup = {};
    regions.forEach((region) => {
        const stateId = cityStateMap[region.region];
        if (!stateId) {
            return;
        }
        if (!lookup[stateId]) {
            lookup[stateId] = [];
        }
        lookup[stateId].push(region);
    });
    return lookup;
}

function pickBestRegion(regions) {
    return regions.reduce((best, candidate) => {
        if (!best) {
            return candidate;
        }
        return candidate.confidence_score > best.confidence_score ? candidate : best;
    }, null);
}

function paintSVGStates(regions, overlayEnabled) {
    const stateLookup = buildStateLookup(regions);
    document.querySelectorAll("#mapStage svg path").forEach((path) => {
        path.style.fill = baseStateColor;
        path.style.cursor = "default";
        path.style.transition = "fill 0.2s ease";
        path.style.pointerEvents = "all";
        path.setAttribute("stroke", "#ffffff");
        path.setAttribute("stroke-width", "0.8");
    });

    Object.entries(stateLookup).forEach(([stateId, stateRegions]) => {
        const path = document.getElementById(stateId);
        const best = pickBestRegion(stateRegions);
        if (!path || !best) {
            return;
        }
        path.style.fill = overlayEnabled ? overlayColor : actionColors[best.color];
        path.style.opacity = overlayEnabled ? "0.75" : "0.9";
        path.style.cursor = "pointer";
    });
}

function setActiveState(stateId) {
    if (activeStateId) {
        const previous = document.getElementById(activeStateId);
        if (previous) {
            previous.setAttribute("stroke-width", "0.8");
            previous.setAttribute("stroke", "#ffffff");
        }
    }
    activeStateId = stateId;
    if (stateId) {
        const current = document.getElementById(stateId);
        if (current) {
            current.setAttribute("stroke", "#7ec8f7");
            current.setAttribute("stroke-width", "2.5");
        }
    }
}

function positionTooltip(event) {
    const tooltip = document.getElementById("mapTooltip");
    if (!tooltip) {
        return;
    }
    let x = event.clientX + 12;
    let y = event.clientY + 12;
    if (x + 220 > window.innerWidth) {
        x = event.clientX - 210;
    }
    if (y + 110 > window.innerHeight) {
        y = event.clientY - 90;
    }
    tooltip.style.left = `${x}px`;
    tooltip.style.top = `${y}px`;
}

function bindSVGInteraction(regions, overlayEnabled) {
    const stateLookup = buildStateLookup(regions);
    const tooltip = document.getElementById("mapTooltip");

    Object.entries(stateLookup).forEach(([stateId, stateRegions]) => {
        const path = document.getElementById(stateId);
        if (!path) {
            return;
        }

        const freshPath = path.cloneNode(true);
        path.parentNode.replaceChild(freshPath, path);
        const best = pickBestRegion(stateRegions);
        if (!best) {
            return;
        }

        freshPath.addEventListener("mouseenter", (event) => {
            if (stateId !== activeStateId) {
                freshPath.style.opacity = "1";
                freshPath.setAttribute("stroke", "#60a5fa");
                freshPath.setAttribute("stroke-width", "2");
            }
            tooltip.innerHTML = `
                <div class="fw-semibold mb-1" style="font-size: 14px;">${best.region}</div>
                <div class="d-flex align-items-center gap-2 mb-1">
                    <span class="status-pill ${best.color}" style="font-size: 10px; padding: 2px 8px;">${best.action}</span>
                    <span class="small">Confidence: ${best.confidence_score}/100</span>
                </div>
                <div class="small text-secondary">${best.recommended_variant}</div>
                <div class="small" style="color: #60a5fa; margin-top: 4px;">Click to view details →</div>
            `;
            tooltip.classList.remove("d-none");
            positionTooltip(event);
        });

        freshPath.addEventListener("mousemove", positionTooltip);

        freshPath.addEventListener("mouseleave", () => {
            if (stateId !== activeStateId) {
                freshPath.style.fill = overlayEnabled ? overlayColor : actionColors[best.color];
                freshPath.style.opacity = overlayEnabled ? "0.75" : "0.9";
                freshPath.setAttribute("stroke", "#ffffff");
                freshPath.setAttribute("stroke-width", "0.8");
            }
            tooltip.classList.add("d-none");
        });

        freshPath.addEventListener("click", () => {
            setActiveState(stateId);
            paintRegion(best);
            freshPath.style.fill = overlayEnabled ? overlayColor : actionColors[best.color];
            freshPath.style.opacity = "1";
        });
    });
}

function paintRegion(region) {
    document.getElementById("selectedRegionTitle").textContent = `${region.region} | ${toTitle(region.signals.demand_direction)} demand`;
    
    // Sell-through with visual feedback
    const sellThrough = region.signals.sell_through;
    document.getElementById("sellThroughValue").textContent = `${sellThrough}%`;
    document.getElementById("sellThroughBar").style.width = `${sellThrough}%`;
    
    const sellThroughTrend = document.getElementById("sellThroughTrend");
    if (sellThrough >= 85) {
        sellThroughTrend.className = "metric-trend up";
        sellThroughTrend.innerHTML = '<span>↑</span><span>Strong</span>';
        sellThroughTrend.style.display = 'inline-flex';
    } else if (sellThrough >= 70) {
        sellThroughTrend.className = "metric-trend neutral";
        sellThroughTrend.innerHTML = '<span>→</span><span>Moderate</span>';
        sellThroughTrend.style.display = 'inline-flex';
    } else {
        sellThroughTrend.className = "metric-trend down";
        sellThroughTrend.innerHTML = '<span>↓</span><span>Weak</span>';
        sellThroughTrend.style.display = 'inline-flex';
    }

    // Conversion with trend
    const conversionScaled = Math.min(100, Math.round(region.signals.inquiry_to_booking * 7.5));
    document.getElementById("conversionValue").textContent = `${region.signals.inquiry_to_booking}%`;
    document.getElementById("conversionBar").style.width = `${conversionScaled}%`;
    
    const conversionTrend = document.getElementById("conversionTrend");
    const trendText = document.getElementById("conversionTrendText");
    const trend = region.signals.conversion_trend;
    
    if (trend === 'rising') {
        conversionTrend.className = "metric-trend up";
        trendText.innerHTML = '↑ Rising';
    } else if (trend === 'falling') {
        conversionTrend.className = "metric-trend down";
        trendText.innerHTML = '↓ Falling';
    } else {
        conversionTrend.className = "metric-trend neutral";
        trendText.innerHTML = '→ Stable';
    }
    conversionTrend.style.display = 'inline-flex';

    // Gap intensity
    const gapIntensity = computeGapIntensity(region);
    document.getElementById("gapValue").textContent = `${gapIntensity}/100`;
    document.getElementById("gapBar").style.width = `${gapIntensity}%`;

    // Buyer class chips with animation
    const chips = document.getElementById("buyerClassChips");
    chips.innerHTML = "";
    Object.entries(region.buyer_class_mix)
        .sort((left, right) => right[1] - left[1])
        .forEach(([name, value]) => {
            const column = document.createElement("div");
            column.className = "col-6";
            column.innerHTML = `<div class="buyer-chip d-flex justify-content-between"><span>${name}</span><strong>${value}%</strong></div>`;
            chips.appendChild(column);
        });

    // Dispatch panel styling
    const panel = document.getElementById("recommendationPanel");
    panel.classList.remove("green", "amber", "red");
    panel.classList.add(region.color);

    const actionBadge = document.getElementById("actionBadge");
    actionBadge.textContent = region.action;
    actionBadge.className = `action-badge-large ${region.color}`;

    // Dispatch details
    document.getElementById("buyerClass").textContent = region.dominant_buyer_class;
    document.getElementById("variant").textContent = region.recommended_variant;
    document.getElementById("volume").textContent = `${region.recommended_volume} units`;
    document.getElementById("emi").textContent = region.price_window;
    document.getElementById("confidence").textContent = `${region.confidence_score}/100`;
    document.getElementById("topGap").textContent = region.top_competitive_gap;
    document.getElementById("rationale").textContent = region.dispatch_rationale;
}

function bootDashboard() {
    const regions = window.drivenRegions || [];
    if (!regions.length) {
        return;
    }

    let overlayEnabled = false;
    paintSVGStates(regions, overlayEnabled);
    bindSVGInteraction(regions, overlayEnabled);

    const svg = document.querySelector("#mapStage svg");
    if (svg) {
        svg.setAttribute("width", "100%");
        svg.setAttribute("height", "100%");
        svg.style.display = "block";
    }

    const initialRegion = pickBestRegion(regions);
    if (initialRegion) {
        setActiveState(cityStateMap[initialRegion.region]);
        paintRegion(initialRegion);
    }

    const toggle = document.getElementById("gapOverlayToggle");
    if (!toggle) {
        return;
    }
    toggle.addEventListener("change", (event) => {
        overlayEnabled = event.target.checked;
        paintSVGStates(regions, overlayEnabled);
        bindSVGInteraction(regions, overlayEnabled);
        if (activeStateId) {
            setActiveState(activeStateId);
        }
    });
}

function heatClass(value) {
    if (value >= 65) {
        return "heat-strong";
    }
    if (value >= 50) {
        return "heat-mid";
    }
    return "heat-low";
}

function renderGapHeatmap(rows) {
    const table = document.getElementById("gapHeatTableBody");
    if (!table) {
        return;
    }
    table.innerHTML = "";
    rows.forEach((row) => {
        const tableRow = document.createElement("tr");
        tableRow.innerHTML = `
            <td>${row.region}</td>
            <td class="gap-cell ${heatClass(row.pricing_gap)}">${row.pricing_gap}</td>
            <td class="gap-cell ${heatClass(row.sentiment_failure)}">${row.sentiment_failure}</td>
            <td class="gap-cell ${heatClass(row.variant_mismatch)}">${row.variant_mismatch}</td>
            <td class="gap-cell ${heatClass(row.service_hole)}">${row.service_hole}</td>
        `;
        table.appendChild(tableRow);
    });
}

function bootAnalytics() {
    const payload = window.analyticsPayload;
    if (!payload || typeof Chart === "undefined") {
        return;
    }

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
            },
        },
    });

    new Chart(document.getElementById("confidenceChart"), {
        type: "bar",
        data: {
            labels: payload.region_names,
            datasets: [{
                label: "Confidence Score",
                data: payload.confidence_series,
                backgroundColor: payload.confidence_series.map((score) => {
                    if (score >= 75) {
                        return "#27c676";
                    }
                    if (score >= 55) {
                        return "#f3b64d";
                    }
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
            },
        },
    });

    new Chart(document.getElementById("demandDirectionChart"), {
        type: "bar",
        data: {
            labels: ["Rising", "Flat", "Falling"],
            datasets: [{
                label: "Markets",
                data: [payload.demand_directions.rising, payload.demand_directions.flat, payload.demand_directions.falling],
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
