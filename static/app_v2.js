const CIRCUMFERENCE = 251.33;
const CITY_STATE = {
  "Delhi NCR": "INDL", "Mumbai": "INMH", "Bangalore": "INKA",
  "Hyderabad": "INTG", "Pune": "INMH", "Jaipur": "INRJ",
  "Indore": "INMP", "Surat": "INGJ", "Coimbatore": "INTN",
  "Kochi": "INKL", "Lucknow": "INUP", "Chandigarh": "INPB"
};

const ACTION_COLOR = {
  dispatch: "#10b981",
  hold: "#f59e0b",
  redirect: "#ef4444"
};

let activeRegion = null;
let activeFilters = { action: "all", conf: "all" };

function cap(str) {
  return str ? str.charAt(0).toUpperCase() + str.slice(1) : "";
}

function colorForAction(action) {
  return ACTION_COLOR[(action || "").toLowerCase()] || "#2a3a5c";
}

function darken(hex, amount) {
  const r = parseInt(hex.slice(1, 3), 16);
  const g = parseInt(hex.slice(3, 5), 16);
  const b = parseInt(hex.slice(5, 7), 16);
  const f = 1 - amount * 0.4;
  return `rgb(${Math.round(r * f)},${Math.round(g * f)},${Math.round(b * f)})`;
}

function updateTimestamp() {
  const el = document.getElementById("lastUpdated");
  if (el) el.textContent = new Date().toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit" });
}

function animateGauge(arcId, valId, value, max = 100) {
  const arc = document.getElementById(arcId);
  const txt = document.getElementById(valId);
  if (!arc || !txt) return;

  const pct = Math.min(Math.max(value, 0), max) / max;
  const target = CIRCUMFERENCE * (1 - pct);

  arc.style.strokeDasharray = CIRCUMFERENCE;
  arc.style.strokeDashoffset = CIRCUMFERENCE;
  arc.getBoundingClientRect();
  arc.style.transition = "stroke-dashoffset 1s ease";
  arc.style.strokeDashoffset = target;

  const start = Date.now();
  const duration = 900;
  function tick() {
    const elapsed = Date.now() - start;
    const progress = Math.min(elapsed / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    txt.textContent = Math.round(value * eased);
    if (progress < 1) requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
}

function drawSparkline(canvasId, data) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  const dpr = window.devicePixelRatio || 1;
  const rect = canvas.parentElement.getBoundingClientRect();
  canvas.width = rect.width * dpr;
  canvas.height = 80 * dpr;
  canvas.style.width = rect.width + "px";
  canvas.style.height = "80px";

  const ctx = canvas.getContext("2d");
  ctx.scale(dpr, dpr);

  const W = rect.width, H = 80, PX = 12, PY = 10;
  const max = Math.max(...data), min = Math.min(...data);
  const range = max - min || 1;
  const stepX = (W - PX * 2) / (data.length - 1);

  const pts = data.map((v, i) => ({
    x: PX + i * stepX,
    y: H - PY - ((v - min) / range) * (H - PY * 2)
  }));

  const grad = ctx.createLinearGradient(0, 0, 0, H);
  grad.addColorStop(0, "rgba(59,130,246,0.25)");
  grad.addColorStop(1, "rgba(59,130,246,0)");

  ctx.beginPath();
  ctx.moveTo(pts[0].x, H - PY);
  pts.forEach(p => ctx.lineTo(p.x, p.y));
  ctx.lineTo(pts[pts.length - 1].x, H - PY);
  ctx.closePath();
  ctx.fillStyle = grad;
  ctx.fill();

  ctx.beginPath();
  pts.forEach((p, i) => i === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y));
  ctx.strokeStyle = "#3b82f6";
  ctx.lineWidth = 2.5;
  ctx.stroke();

  pts.forEach((p, i) => {
    ctx.beginPath();
    ctx.arc(p.x, p.y, 4, 0, Math.PI * 2);
    ctx.fillStyle = i === pts.length - 1 ? "#10b981" : "#3b82f6";
    ctx.fill();
  });
}

function drawTrendChart(canvasId, data) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  const dpr = window.devicePixelRatio || 1;
  const rect = canvas.parentElement.getBoundingClientRect();
  canvas.width = rect.width * dpr;
  canvas.height = 80 * dpr;
  canvas.style.width = rect.width + "px";
  canvas.style.height = "80px";

  const ctx = canvas.getContext("2d");
  ctx.scale(dpr, dpr);

  const W = rect.width, H = 80, PX = 8, PY = 8;
  const max = Math.max(...data), min = Math.min(...data);
  const range = max - min || 1;
  const stepX = (W - PX * 2) / (data.length - 1);

  const pts = data.map((v, i) => ({
    x: PX + i * stepX,
    y: H - PY - ((v - min) / range) * (H - PY * 2)
  }));

  ctx.beginPath();
  pts.forEach((p, i) => {
    if (i === 0) ctx.moveTo(p.x, p.y);
    else {
      const prev = pts[i - 1];
      const cx = (prev.x + p.x) / 2;
      ctx.bezierCurveTo(cx, prev.y, cx, p.y, p.x, p.y);
    }
  });
  ctx.strokeStyle = "#3b82f6";
  ctx.lineWidth = 2.5;
  ctx.stroke();

  pts.forEach((p, i) => {
    ctx.beginPath();
    ctx.arc(p.x, p.y, 4, 0, Math.PI * 2);
    ctx.fillStyle = i === pts.length - 1 ? "#10b981" : "#3b82f6";
    ctx.fill();
  });
}

function buildStateLookup(regions) {
  const lookup = {};
  regions.forEach(region => {
    const sid = CITY_STATE[region.region];
    if (!sid) return;
    if (!lookup[sid] || region.confidence_score > lookup[sid].confidence_score) {
      lookup[sid] = region;
    }
  });
  return lookup;
}

function paintMap(regions) {
  const lookup = buildStateLookup(regions);

  document.querySelectorAll("#mapStageV2 svg path").forEach(path => {
    path.style.fill = "#1e2535";
    path.style.opacity = "0.7";
    path.style.cursor = "default";
  });

  Object.entries(lookup).forEach(([sid, region]) => {
    const path = document.getElementById(sid);
    if (!path) return;

    const base = colorForAction(region.action);
    const intensity = (region.confidence_score || 70) / 100;
    const fill = darken(base, 1 - intensity);

    path.style.fill = fill;
    path.style.opacity = "1";
    path.style.cursor = "pointer";
  });
}

function bindMapInteractions(regions) {
  const lookup = buildStateLookup(regions);
  const tooltip = document.getElementById("mapTooltipV2");

  Object.entries(lookup).forEach(([sid, region]) => {
    const old = document.getElementById(sid);
    if (!old) return;
    const path = old.cloneNode(true);
    old.parentNode.replaceChild(path, old);

    const actionColor = colorForAction(region.action);

    path.addEventListener("mouseenter", e => {
      path.style.opacity = "0.75";
      tooltip.innerHTML = `
        <div class="tt-name">${region.region}</div>
        <div class="tt-row">
          <span class="tt-badge" style="background:${actionColor}">${cap(region.action)}</span>
          <span class="tt-conf">Confidence ${region.confidence_score}/100</span>
        </div>
        <div class="tt-stat">Sell-through <strong>${region.signals.sell_through}%</strong></div>
        <div class="tt-stat">Variant <strong>${region.recommended_variant}</strong></div>
        <div class="tt-cta">Click to view full dispatch card →</div>
      `;
      tooltip.classList.add("visible");
      positionTooltip(e);
    });

    path.addEventListener("mousemove", positionTooltip);

    path.addEventListener("mouseleave", () => {
      path.style.opacity = "1";
      tooltip.classList.remove("visible");
    });

    path.addEventListener("click", () => selectRegion(region));
  });
}

function positionTooltip(e) {
  const tt = document.getElementById("mapTooltipV2");
  let x = e.clientX + 14, y = e.clientY + 14;
  if (x + 260 > window.innerWidth) x = e.clientX - 270;
  if (y + 200 > window.innerHeight) y = e.clientY - 210;
  tt.style.left = x + "px";
  tt.style.top = y + "px";
}

function selectRegion(region) {
  activeRegion = region;

  document.getElementById("selectedRegionName").textContent = region.region;
  const tag = document.getElementById("selectedRegionTag");
  tag.textContent = cap(region.signals.demand_direction) + " Demand";
  tag.className = "region-tag region-tag--" + (region.signals.demand_direction || "stable").toLowerCase();

  const st = region.signals.sell_through;
  const arcST = document.getElementById("arcSellThrough");
  arcST.className = "gauge-arc " + (st >= 75 ? "gauge-arc--green" : st >= 50 ? "gauge-arc--amber" : "gauge-arc--red");
  animateGauge("arcSellThrough", "valSellThrough", st, 100);

  const dST = document.getElementById("deltaSellThrough");
  dST.innerHTML = st >= 85 ? "↑ +5% vs last month" : "↓ −2% vs last month";
  dST.className = "gauge-delta " + (st >= 85 ? "up" : "down");

  const gaps = region.competitor_gaps || {};
  const vals = Object.values(gaps);
  const gapVal = vals.length ? Math.round(vals.reduce((a, b) => a + b, 0) / vals.length) : 61;

  const arcGap = document.getElementById("arcGap");
  arcGap.className = "gauge-arc " + (gapVal >= 75 ? "gauge-arc--green" : gapVal >= 50 ? "gauge-arc--amber" : "gauge-arc--red");
  animateGauge("arcGap", "valGap", gapVal, 100);

  const dGap = document.getElementById("deltaGap");
  dGap.innerHTML = "↓ −8 vs last month";
  dGap.className = "gauge-delta down";

  const conv = region.signals.inquiry_to_booking;
  document.getElementById("valConversion").textContent = conv + "%";
  drawTrendChart("conversionTrendChart", [10.2, 10.8, 11.5, 11.2, 12.1, conv]);

  const dConv = document.getElementById("deltaConversion");
  const convUp = region.signals.conversion_trend === "rising";
  dConv.innerHTML = convUp ? "↑ +1.2% vs last month" : "↓ −0.5% vs last month";
  dConv.className = "gauge-delta " + (convUp ? "up" : "down");

  const card = document.getElementById("dispatchCard");
  card.className = "dispatch-card";
  if (region.confidence_score >= 75) card.classList.add("dc--high");
  else if (region.confidence_score >= 50) card.classList.add("dc--mid");
  else card.classList.add("dc--low");

  const badge = document.getElementById("dcBadge");
  badge.textContent = cap(region.action);
  badge.className = "dc-badge dc-badge--" + (region.color || region.action.toLowerCase());

  const vol = region.recommended_volume;
  document.getElementById("dcVolume").textContent = vol;
  document.getElementById("dcProgressFill").style.width = Math.min((vol / 500) * 100, 100) + "%";

  document.getElementById("dcBuyerClass").textContent = region.dominant_buyer_class || "—";
  document.getElementById("dcVariant").textContent = region.recommended_variant || "—";
  document.getElementById("dcEmi").textContent = region.price_window || "—";
  document.getElementById("dcConfidence").textContent = region.confidence_score + "/100";
  document.getElementById("dcRationale").textContent = region.dispatch_rationale || "—";

  highlightActiveState(region);
}

function highlightActiveState(region) {
  document.querySelectorAll("#mapStageV2 svg path").forEach(p => {
    p.style.strokeWidth = "";
    p.style.stroke = "";
  });

  const sid = CITY_STATE[region.region];
  const path = sid && document.getElementById(sid);
  if (path) {
    path.style.stroke = "#ffffff";
    path.style.strokeWidth = "2";
  }
}

function applyFilters(regions) {
  return regions.filter(r => {
    const actionMatch = activeFilters.action === "all" || r.action.toLowerCase() === activeFilters.action;
    const confScore = r.confidence_score;
    const confMatch =
      activeFilters.conf === "all" ? true :
      activeFilters.conf === "high" ? confScore >= 75 :
      activeFilters.conf === "mid" ? confScore >= 50 && confScore < 75 :
      confScore < 50;
    return actionMatch && confMatch;
  });
}

function refreshMap() {
  const regions = window.drivenRegions || [];
  const filtered = applyFilters(regions);

  document.querySelectorAll("#mapStageV2 svg path").forEach(path => {
    path.style.fill = "#1e2535";
    path.style.opacity = "0.4";
    path.style.cursor = "default";
    path.style.stroke = "";
  });

  paintMap(filtered);
  bindMapInteractions(filtered);

  if (activeRegion) highlightActiveState(activeRegion);
}

function bindFilterPills() {
  document.querySelectorAll("#filterAction .fpill").forEach(pill => {
    pill.addEventListener("click", function() {
      document.querySelectorAll("#filterAction .fpill").forEach(p => p.classList.remove("active"));
      this.classList.add("active");
      activeFilters.action = this.dataset.filter;
      refreshMap();
    });
  });

  document.querySelectorAll("#filterConfidence .fpill").forEach(pill => {
    pill.addEventListener("click", function() {
      document.querySelectorAll("#filterConfidence .fpill").forEach(p => p.classList.remove("active"));
      this.classList.add("active");
      activeFilters.conf = this.dataset.conf;
      refreshMap();
    });
  });
}

function bindModePills() {
  document.querySelectorAll("#mapModePills .mode-pill").forEach(pill => {
    pill.addEventListener("click", function() {
      document.querySelectorAll("#mapModePills .mode-pill").forEach(p => p.classList.remove("active"));
      this.classList.add("active");
    });
  });
}

function bindTopBarButtons() {
  const refresh = document.getElementById("btnRefresh");
  if (refresh) {
    refresh.addEventListener("click", () => {
      updateTimestamp();
    });
  }

  const exp = document.getElementById("btnExport");
  if (exp) {
    exp.addEventListener("click", () => {
      const regions = window.drivenRegions || [];
      const csvRows = [
        ["Region", "Action", "Confidence", "Sell-through", "Volume", "Variant"],
        ...regions.map(r => [r.region, r.action, r.confidence_score, r.signals.sell_through, r.recommended_volume, r.recommended_variant])
      ];
      const csv = csvRows.map(r => r.join(",")).join("\n");
      const blob = new Blob([csv], { type: "text/csv" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "driven_regions.csv";
      a.click();
    });
  }
}

function initDashboard() {
  const regions = window.drivenRegions || [];
  if (!regions.length) return;

  updateTimestamp();
  setInterval(updateTimestamp, 60000);

  paintMap(regions);
  bindMapInteractions(regions);
  bindFilterPills();
  bindModePills();
  bindTopBarButtons();

  drawSparkline("demandSparkline", [3200, 3350, 3280, 3420, 3500, 3480, 3635]);

  const initial = regions.find(r => r.region === "Bangalore") || regions[0];
  if (initial) selectRegion(initial);
}

document.addEventListener("DOMContentLoaded", () => {
  if (window.pageType === "dashboard_v2") initDashboard();
});
