Title: Data
Date: 2026-12-24
Slug: data
Summary: Live air quality and links to official environment data for Nepal.


## Air quality now

<div id="aqi" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px"></div>
<p id="aqi-note">Loading air quality…</p>
<script>
(function () {
  var cities = ["Kathmandu", "Pokhara", "Bharatpur"];
  var bands = [[50, "Good", "#1b7a3d"], [100, "Moderate", "#7a5c00"], [150, "Unhealthy for sensitive groups", "#a84300"],
               [200, "Unhealthy", "#b3203c"], [300, "Very unhealthy", "#6b2a86"], [Infinity, "Hazardous", "#5c0f1f"]];
  var box = document.getElementById("aqi"), note = document.getElementById("aqi-note");
  function line(tag, text, css) { var e = document.createElement(tag); e.textContent = text; e.style.cssText = css; return e; }
  fetch("https://air-quality-api.open-meteo.com/v1/air-quality?latitude=27.7172,28.2096,27.6833&longitude=85.324,83.9856,84.4333&current=us_aqi,pm2_5&timezone=Asia%2FKathmandu")
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (rows) {
      rows.forEach(function (row, i) {
        var v = row.current.us_aqi, b = v == null ? null : bands.find(function (x) { return v <= x[0]; });
        var c = document.createElement("div"); c.style.cssText = "padding:16px;background:#e4eeec";
        c.append(line("strong", cities[i], "display:block"),
                 line("span", v == null ? "–" : Math.round(v), "display:block;font-size:44px;font-weight:700;line-height:1.1;color:" + (b ? b[2] : "#51625f")),
                 line("span", b ? b[1] : "No reading", "display:block"));
        box.append(c);
      });
      note.textContent = "US air quality index, modelled estimate for " + rows[0].current.time.replace("T", " ") + " Nepal time. Source: Open-Meteo, using Copernicus CAMS data.";
    })
    .catch(function () { note.textContent = "Air quality is not available right now. Try the monitoring links below."; });
})();
</script>

## Air quality

- [Government air quality monitoring](https://pollution.gov.np/portal/){target="_blank" rel="noopener"}: Readings from official monitoring stations. Department of Environment.
- [AQICN Nepal map](https://aqicn.org/map/nepal/){target="_blank" rel="noopener"}: Live air quality index map. World Air Quality Index project.
- [OpenAQ Explorer](https://explore.openaq.org/){target="_blank" rel="noopener"}: Open air quality measurements to view and download. OpenAQ.

## Floods and rain

- [Flood monitoring](https://dhm.gov.np/hydrology/floodMonitoring){target="_blank" rel="noopener"}: River and rainfall status against warning levels. Department of Hydrology and Meteorology.
- [River Watch](https://www.dhm.gov.np/hydrology/river-watch){target="_blank" rel="noopener"}: River levels by station. Department of Hydrology and Meteorology.
- [Rainfall Watch map](https://www.dhm.gov.np/hydrology/rainfall-watch-map){target="_blank" rel="noopener"}: Rainfall by station. Department of Hydrology and Meteorology.
- [Global flood monitoring](https://global-flood.emergency.copernicus.eu/){target="_blank" rel="noopener"}: Satellite flood maps and forecasts. Copernicus, European Union.

## Disasters

- [BIPAD portal](https://bipadportal.gov.np/){target="_blank" rel="noopener"}: Disaster incidents, alerts and losses. Government of Nepal.
- [NDRRMA](https://ndrrma.gov.np/){target="_blank" rel="noopener"}: The national disaster risk reduction and management authority.

## Fires and forests

- [FIRMS fire map](https://firms.modaps.eosdis.nasa.gov/map/){target="_blank" rel="noopener"}: Active fires seen by satellite. NASA.
- [Nepal forest loss](https://globalnaturewatch.org/dashboards/country/NPL/){target="_blank" rel="noopener"}: Tree cover and deforestation. Global Nature Watch.
- [Department of Forests](https://dof.gov.np/){target="_blank" rel="noopener"}: Official forest information. Government of Nepal.

## Glaciers and mountains

- [Regional Database System](https://rds.icimod.org/){target="_blank" rel="noopener"}: Datasets for the Hindu Kush Himalaya. ICIMOD.
- [Glacial lake inventory, 2020](https://nepal.un.org/en/94752-inventory-glacial-lakes-and-identification-potentially-dangerous-glacial-lakes-nepal-tar){target="_blank" rel="noopener"}: Potentially dangerous lakes in Nepal, China and India. ICIMOD and UNDP.
- [Glacial Lake Observatory, 2017–2024](https://essd.copernicus.org/articles/18/5143/2026/){target="_blank" rel="noopener"}: Yearly lake dataset for Nepal and shared catchments. Earth System Science Data.

## Parks and wildlife

- [Department of National Parks and Wildlife Conservation](https://dnpwc.gov.np/){target="_blank" rel="noopener"}: Protected areas and species reports. Government of Nepal.
- [Protected Planet: Nepal](https://www.protectedplanet.net/country/NPL){target="_blank" rel="noopener"}: Protected area coverage. UNEP-WCMC and IUCN.

## Open data

- [Open Data Nepal](https://opendatanepal.com/){target="_blank" rel="noopener"}: Free public datasets on Nepal.
- [National Statistics Office](https://nsonepal.gov.np/){target="_blank" rel="noopener"}: Official statistics. Government of Nepal.
