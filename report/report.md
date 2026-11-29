---
format:
  typst:
    papersize: us-letter
    margin:
      x: 1in
      y: 1in
    mainfont: "Times New Roman"
    fontsize: 11pt
    fig-cap-location: bottom
    tbl-cap-location: top
crossref:
  fig-title: "Figure"
  tbl-title: "Table"
  eq-prefix: "Equation"
  title-delim: "."
---

```{=typst}
#set text(font: "Times New Roman", size: 11pt)
#set par(justify: true, leading: 0.62em, spacing: 1.05em, first-line-indent: 0pt)
#set heading(numbering: (..n) => {
  let p = n.pos()
  if p.len() == 1 [#p.first().] else [#p.map(str).join(".")]
})
#show heading: set text(font: "Times New Roman", weight: "bold")
#show heading.where(level: 1): set text(size: 15pt)
#show heading.where(level: 1): set block(above: 1.8em, below: 1.1em)
#show heading.where(level: 2): set text(size: 12.5pt)
#show heading.where(level: 2): set block(above: 1.5em, below: 0.9em)
#show link: set text(font: "Menlo", size: 9pt)
#set figure(gap: 0.9em)
#show figure.where(kind: "quarto-float-fig"): set figure(placement: auto)
#show figure.where(kind: "quarto-float-tbl"): set figure(placement: auto)
#set figure.caption(separator: [ ])
#show figure.caption: it => {
  set text(size: 10pt)
  set par(justify: true)
  set align(left)
  block(width: 100%)[#text(weight: "bold")[#it.supplement #context it.counter.display(it.numbering).] #it.body]
}
#show figure.where(kind: "quarto-float-tbl"): set text(size: 10pt, hyphenate: false)
#show figure.where(kind: "quarto-float-tbl"): set par(justify: false)
#set table(stroke: none, inset: (x: 4pt, y: 4pt))
#set table.hline(stroke: 0.5pt)
#show table: it => block(width: 100%, stroke: (top: 1pt, bottom: 1pt), it)

#align(center)[
  #text(size: 17pt, weight: "bold")[Shade or Shortcut: Sun and Heat on the Walk Home from Transit in Philadelphia]
  #v(0.5em)
  #text(size: 12pt)[Xuanyu Zhou]
]
```

# Abstract {.unnumbered}

Most transit trips in Philadelphia end with a walk from a station or stop to the front door, and on a summer afternoon, much of that walk is spent in the sun. This study asks how much of the sun and heat on that walk a pedestrian can avoid by choosing another route, and how much longer the walk becomes. A 1 m surface model built from 2022 airborne LiDAR supports two models of the sidewalk environment on two hot days in 2025. A ray caster classifies every 2 m of the 7,237 km pedestrian network as sunlit, in tree shade or in building shade for each hour, and the SOLWEIG model computes the Universal Thermal Climate Index (UTCI) at 1 m resolution across the city. For 431,114 residential parcels, the walk from the nearest rapid-transit station or frequent bus or trolley stop is routed three ways, as the shortest path, as the shadiest path under a shade cost that weights shade more as a walk grows longer, and as the coolest path under an equivalent UTCI cost. At 15:00, between 70% and 77% of a shortest walk of 300 to 800 m lies in the sun. The shadiest walk removes 7.8% to 12.4% of that sun with a mean detour below 0.5%, yet 55% to 63% of walks have no shadier alternative. The coolest walk lowers the mean UTCI by 0.54 to 0.72 °C and shortens the distance walked under extreme heat stress by 28% to 32%. Sidewalk density, more than building height or tree canopy, determines whether sun can be avoided. Route choice offers a small gain at almost no cost, but the walk home stays under very strong heat stress, which places the main remedy in shade on the streets that people already use.

**Keywords:** pedestrian routing, urban heat, shade, UTCI, SOLWEIG, airborne LiDAR, public transit

# Introduction

On June 24, 2025, the weather station at Philadelphia International Airport recorded a maximum air temperature of 38.3 °C, the highest of a summer in which 36 days reached at least 32.2 °C. Heat within the city is far from uniform. In a Landsat image taken at 11:40 on July 17, 2024, half of the land surface of Philadelphia exceeded 48.3 °C and the hottest 5% exceeded 53.1 °C. Conditions at pedestrian height also differ from one sidewalk to the next. People who walk are among the most exposed. A pedestrian on a sunny sidewalk absorbs direct sunlight, diffuse sky radiation and the long-wave radiation emitted by hot pavement and walls.

Transit riders cannot avoid this exposure. Every trip by train, subway, trolley or bus ends with a walk from the stop to the destination, and for trips home in the late afternoon, that walk falls in the hottest hours of the day. The street network, however, usually offers more than one way to reach the same door. A parallel street may lie in the shadow of a row of houses or under a continuous line of street trees. The question for planning is therefore not only how hot the walk home is, but how much of its heat a different choice of route could remove, and where the network leaves no such choice.

Shade-aware routing has been studied around metro stations in Dubai (Wen et al., 2025), on a university campus in Arizona (Buo et al., 2026), in the business district of Shenzhen (Xie et al., 2027) and on the street networks of three cities in Europe and North America (Wolf et al., 2025). Most of these studies cover a station area, a campus or a district. None has modeled heat on the full sidewalk network of a city in the United States, connected the routes to where people live and how they reach transit, or compared on the same walks a cost based on shade classes with a cost based on a thermal comfort index.

This study fills that gap for Philadelphia. It models sun, shade and heat on every sidewalk of the city for two hot days in 2025 and compares three routes for the walk home from transit of 431,114 residential parcels. It addresses two questions.

1. On a summer afternoon, how much sun and heat can a pedestrian avoid by taking the shadiest or the coolest route home instead of the shortest, and how much longer is that route?
2. Where does the network offer no cooler alternative, and how does this relate to building height, tree canopy and sidewalk density?

A case study in University City adds indoor passages through campus buildings as a third source of shade. The study contributes a city-wide, reproducible model of sun and heat at pedestrian height on a sidewalk network, a direct comparison of a shade cost and a heat cost on the same set of walks, and a map of where shade routing can and cannot help. The rest of the report reviews related work, describes the data and methods, presents the results and discusses their implications for planning. @fig-workflow summarizes the workflow. A 1 m surface model of the city supports a shadow model and a heat model, both sampled every 2 m along the sidewalk network. The results are aggregated to the edges of a routing graph, on which each walk is routed three times.

![Workflow of the analysis from the input data to the comparison of three routes for each walk.](figures/fig2.png){#fig-workflow width=100%}

# Related work

Thermal comfort outdoors depends on air temperature, humidity and wind, but in hot and sunny weather the radiation load on the body dominates. Mean radiant temperature summarizes this load as the temperature of a uniform enclosure that would exchange the same radiation with a person. Field measurements with mobile instruments show that it differs far more between sun and shade on the same street than air temperature does, which makes shade the most effective protection for pedestrians in hot weather (Middel & Krayenhoff, 2019). The Universal Thermal Climate Index (UTCI) combines mean radiant temperature with air temperature, humidity and wind into an equivalent temperature derived from a model of human thermoregulation (Jendritzky et al., 2012). Its operational procedure defines heat-stress categories, with strong heat stress above 32 °C, very strong heat stress above 38 °C and extreme heat stress above 46 °C (Bröde et al., 2012). These categories make the index suitable for comparing walks in terms of physiological risk.

Modeling radiation at street level requires the three-dimensional form of the city. Airborne LiDAR provides building and tree heights at a resolution of about 1 m and has become the standard source for shadow casting in urban climate studies. SOLWEIG computes shadows, sky view factors and the radiation fluxes from the sky, the ground and walls to give mean radiant temperature on a raster grid (Lindberg et al., 2008). Later versions treat trees as a separate canopy layer with partial transmission of sunlight (Lindberg & Grimmond, 2011), and measurements of single urban trees place the transmissivity of foliated crowns between 1.3% and 5.3% (Konarska et al., 2014). The model was long limited to small areas by computing time. A recent GPU implementation runs it over large domains (Kamath et al., 2026) and makes a city-wide model at 1 m resolution feasible.

Studies of route choice show that pedestrians trade distance for shade. In controlled experiments in Singapore, a meter walked in shade was perceived as about 0.86 of a meter walked in the sun (Melnikov et al., 2022). Routing studies build on this trade-off. Wolf et al. (2025) introduced a sun avoidance parameter and a measure of how much shade a street network lets walkers reach. Wen et al. (2025) let the weight of shade grow with the distance already walked, distinguished tree, building and indoor shade, and proposed an Indoor Contribution Index to measure how much indoor passages add. Buo et al. (2026) routed walks on forecasts of mean radiant temperature. Xie et al. (2027) compared shortest, sun-avoiding and thermal-safety routes for office-to-metro commutes in Shenzhen and examined how the benefit of route choice changes over the day.

# Study area and data

Philadelphia is the sixth-largest city in the United States, with about 1.6 million residents. It has a humid subtropical climate with hot and humid summers. Its street network ranges from the dense rowhouse grid of South and North Philadelphia and the high-rise core of Center City to the curving suburban streets of the Northeast and the wooded hills of the Northwest. Transit is provided by the Southeastern Pennsylvania Transportation Authority (SEPTA) through Regional Rail, two subway lines, a trolley tunnel and an extensive surface network of bus and trolley routes.

The analysis uses two hot and clear days, June 24 and July 29, 2025, on which the airport recorded maximum air temperatures of 38.3 °C and 36.7 °C. Hourly weather comes from the ERA5 reanalysis (Hersbach et al., 2020). One ERA5 cell covers the whole city, so air temperature, humidity and wind are uniform in space, and spatial differences in the heat model come from radiation alone.

The data sources are listed in @tbl-data.

| Data | Provider | Use |
|:--------------------|:----------------------|:-----------------------|
| Airborne LiDAR, March 2022 | City of Philadelphia, distributed by NOAA and PASDA | Ground, building and tree heights at 1 m |
| Building footprints | City of Philadelphia | Building outlines and recorded heights |
| Land cover 2018 | PASDA | Tree canopy mask and surface types |
| Canopy height model CHMv2 | Meta and World Resources Institute | Trees in a 1 km band outside the city |
| Pedestrian network | Delaware Valley Regional Planning Commission (DVRPC) | Sidewalks and crosswalks |
| OpenStreetMap | OpenStreetMap contributors | Bridges, covered walkways and campus footways |
| Transit timetable, fall 2026 | SEPTA | Stations and frequent stops |
| Property assessment parcels | City of Philadelphia | Homes where walks end |
| ERA5 hourly reanalysis | Copernicus Climate Change Service through Open-Meteo | Weather for the heat model |
| Entrances and indoor passages | Mapped for this study | Indoor walking in University City |
| Landsat 8 land surface temperature, July 17, 2024 | U.S. Geological Survey | Surface temperature in the introduction |
| Daily air temperature at Philadelphia International Airport | NOAA Regional Climate Centers | Summer air temperature in the introduction |

: Data sources, providers and uses. {#tbl-data}

The walks start at transit stops. Every rapid-transit station is included, which gives 116 stations on Regional Rail, the L and B subway lines and the T trolley tunnel. A surface stop is included when at least six vehicles an hour depart on a single route in a single direction between 15:00 and 19:00 on a representative weekday, October 28, 2026, which gives 1,605 frequent bus and trolley stops. The walks end at the 522,773 residential parcels of the city. Each parcel is linked to the nearest of these stops along the network, and 431,114 parcels lie within 1.2 km of one (@fig-study). The other 91,659 parcels, 17.5% of the total, are concentrated in the Northeast and in Roxborough and are not part of the sample.

![Study area, transit stops and residential parcels in Philadelphia. Gray points are homes within 1.2 km of network distance of a rapid-transit station or frequent bus or trolley stop, and red points are homes beyond that distance. Gray points show a random sample of 60,000 homes.](figures/fig1.png){#fig-study width=100%}

# Methods

## Surface model and shade

Ground returns and the highest returns of the LiDAR survey give a digital elevation model and a digital surface model at 1 m. Their difference, the height above ground, was divided into three classes. Pixels inside building footprints are buildings, pixels in the 2018 canopy mask that are at least 2 m tall are trees, and smooth raised areas outside both, such as bridges and rail viaducts, are structures. Beyond the city limit, trees come from the CHMv2 canopy height model so that they can shade sidewalks near the boundary. Gaps in roofs and in leaf-off tree crowns were filled, and buildings completed after the survey were raised to their recorded heights. Trees cover 16.7% of the city with a median height of 15 m. Compared with the heights recorded by the city for 541,222 buildings, the LiDAR heights are 0.47 m lower at the median, with a Spearman correlation of 0.84. @fig-surface shows the model for University City.

![Surface model of University City. (a) Building heights and bridges or other structures. (b) Tree heights, with buildings in light gray.](figures/fig3.png){#fig-surface width=100%}

Sample points were placed every 2 m along the 7,237 km of sidewalks and crossings, which gives 3.62 million points. For each hour from 8:00 to 19:00 on both days, the sun position was computed for 30 minutes before the hour, the convention SOLWEIG uses for hourly mean radiation, so that the shade and heat models describe the same moments. From each point, 1.5 m above the ground or above the deck on a bridge, a ray was traced toward the sun. A point is in building shade if a building, a structure or the terrain blocks the ray, in tree shade if only trees block it and in the sun otherwise. Covered walkways, 4.2 km in total, are always in building shade. For each sidewalk edge and hour, the sample points give the length in the sun, in tree shade and in building shade.

## Heat model

Mean radiant temperature and UTCI were computed with SOLWEIG 2022a (Lindberg et al., 2008) from the surface model, the 2018 land cover and the hourly ERA5 weather. Tree crowns let 3% of direct sunlight through, within the measured range (Konarska et al., 2014). The city was modeled in tiles of 1 km, each with a margin of 400 m so that tall buildings outside a tile still cast shadows into it. UTCI values were read at the same sample points as the shadow model, and each edge receives its length-weighted mean UTCI for every hour.

## Route costs

The routing graph has 90,627 nodes and 131,329 edges. Three routes are computed for every walk. The shortest route minimizes length. The shadiest route minimizes a shade cost in which shade counts for more as a walk grows longer (Wen et al., 2025),

$$
C_{\text{shade}} = L_{\text{sun}} + (1 - 0.5\,\theta)\,L_{\text{tree}} + (1 - \theta)\,L_{\text{building}} + (1 - 1.5\,\theta)\,L_{\text{indoor}},
$$ {#eq-shade}

where *L* is the length walked in each condition and *θ* is the shade weight. A meter in the sun costs one meter, a meter in building shade costs less by the shade weight, a meter in tree shade by half of it and a meter indoors by one and a half times it. The shade weight grows with the distance already walked, *l*, following a logistic curve,

$$
\theta(l) = \frac{a}{1 + e^{-k\,(l - l_0)}} + b,
$$ {#eq-theta}

with *a* = 0.396, *k* = 0.0111 per meter, *l*~0~ = 860 m and *b* = 0.196. The weight stays near 0.20 for the first 500 m and rises to 0.33 at 800 m and 0.58 at 1,200 m (@fig-theta). Shade therefore matters little on short walks and much more on long ones.

![Shade weight θ as a function of the distance already walked. The points mark the weight at 300, 800 and 1,200 m.](figures/fig4.png){#fig-theta width=100%}

The coolest route uses the same weight but prices each meter by its UTCI instead of its shade class,

$$
C_{\text{heat}} = \sum_{e} L_e \,(1 - \theta\, r_e), \qquad r_e = \frac{U_{\text{sun}} - U_e}{U_{\text{sun}} - U_{\text{building}}},
$$ {#eq-heat}

where *L*~e~ and *U*~e~ are the length and mean UTCI of edge *e*, and *U*~sun~ and *U*~building~ are the medians of UTCI at sunlit and at building-shaded sample points across the city in that hour. A meter as hot as a typical sunlit sidewalk costs one meter, and a meter as cool as typical building shade costs the same as in @eq-shade. Every other meter is priced in proportion to its UTCI. A negative *r*~e~ marks an edge that is hotter than a typical sunlit sidewalk, such as a sidewalk beside a sunlit wall, and raises its cost above one meter per meter, which penalizes such hot spots. A value above one marks an edge cooler than typical building shade and lowers its cost further. The value of *r*~e~ is limited to the range from −1 to 1.5, so that a few extreme edges cannot dominate a route. Indoor passages have no UTCI, so the coolest route stays outdoors.

All three routes are found with Dijkstra's algorithm (Dijkstra, 1959), with the shade weight evaluated at the distance walked when an edge is entered.

## Walk sample and metrics

Each residential parcel generates one walk from its nearest station or frequent stop. The stop selection matters. With every stop in the timetable, the median walk would be 113 m, too short for any choice of route. With rapid-transit stations and frequent stops, the median walk is 407 m and 82% of homes are still within 1.2 km. Walks are grouped by length into walks under 300 m, walks of 300 to 800 m and walks of 800 to 1,200 m, and by the type of the origin into walks from rapid-transit stations and walks from frequent bus or trolley stops. The routes are computed from the stop to the home.

@tbl-metrics defines the metrics. The share of walks with no shadier alternative counts walks for which the shadiest route avoids less than 2% of the sun on the shortest route. The distribution of sun reduction has a spike at zero, where the shadiest route is the shortest route, and becomes continuous from about 2%, so the threshold is placed where the spike ends.

| Metric | Definition |
|:-----------------|:------------------------------------------------|
| Sun share | Length in the sun on the shortest route divided by its total length |
| Sun reduction | Difference between the sun on the shortest and on the shadiest route, divided by the sun on the shortest route |
| Weighted exposure reduction | Difference between the shade cost of the shortest and of the shadiest route, divided by the shade cost of the shortest route |
| Detour | Difference between the length of a route and the shortest length, divided by the shortest length |
| No shadier alternative | Sun reduction below 2% |
| Mean UTCI | Length-weighted mean UTCI along a route |
| UTCI reduction | Mean UTCI of the shortest route minus the mean UTCI of the shadiest or coolest route |
| Extreme heat stress | Length of a route with a UTCI of at least 46 °C |
| Indoor Contribution Index | Indoor share of the shade on the shadiest route, multiplied by the relative length saved against the shortest outdoor route, and negative when the shadiest route is longer |

: Route metrics and their definitions. {#tbl-metrics}

Spatial patterns were examined on a grid of 500 m cells, using walks of 300 to 800 m from frequent stops so that cells are compared at a similar walk length. Cells with at least 20 such walks were described by four indicators, the mean sun share, sun reduction, detour and share of walks with no shadier alternative. The standardized indicators were grouped with k-means. Silhouette scores were between 0.35 and 0.37 for three to six clusters, so the clusters divide a continuous gradient rather than separate distinct types, and three clusters were kept for a readable summary. Each cell was also described by the mean building height, tree canopy cover and sidewalk density, which were not used in the clustering, and their association with the indicators was measured with Spearman correlations. Rapid-transit stations with at least 50 walks of 300 to 800 m were ranked by mean sun reduction.

The University City case study adds 35.6 km of OpenStreetMap campus footways to the sidewalk network and 81 indoor passages, 4.4 km in total, through 41 buildings with 125 mapped entrances. Three scenarios are compared. The first allows outdoor walking only, the second also opens the buildings that do not require a Penn identification card, and the third opens all mapped buildings. Two samples are routed under each scenario, 3,000 campus walks of 300 to 1,200 m between buildings and 5,204 walks from 11 rapid-transit stations to buildings within 1.2 km. In every scenario, the reference is the shortest outdoor route.

# Results

## Sun exposure on the walk home

Most of the walk home is in the sun. At 15:00, 77% of the length of a shortest walk of 300 to 800 m from a frequent stop and 70% from a rapid-transit station is sunlit (@tbl-sun). The shadiest route reduces this sun by 7.8% for walks from frequent stops and by 12.4% for walks from stations. The mean detour is 0.37% and 0.48%, and 95% of shadiest routes are at most 2.6% longer than the shortest route. The weighted exposure falls much less than the sun, by 0.84% and 1.55%, because with a shade weight near 0.20 each meter of sun avoided lowers the cost by at most about 0.2 m.

| Origin | Walk length (m) | Walks per day | Sun share (%) | Sun reduction (%) | Mean detour (%) | 95th percentile detour (%) | No shadier alternative (%) |
|:---------|:---------|-------:|------:|-------:|-------:|---------:|---------:|
| Frequent stop | under 300 | 185,230 | 78 | 3.2 | 0.14 | 0.7 | 88 |
| Frequent stop | 300 to 800 | 135,386 | 77 | 7.8 | 0.37 | 2.4 | 63 |
| Frequent stop | 800 to 1,200 | 33,147 | 78 | 7.2 | 0.42 | 2.0 | 54 |
| Station | under 300 | 17,074 | 66 | 4.3 | 0.20 | 1.2 | 85 |
| Station | 300 to 800 | 45,393 | 70 | 12.4 | 0.48 | 2.6 | 55 |
| Station | 800 to 1,200 | 14,884 | 71 | 14.1 | 0.45 | 2.1 | 48 |

: Sun share, sun reduction, detour and share of walks with no shadier alternative by origin and walk length at 15:00, with both days pooled. {#tbl-sun}

For most walks, the network offers no meaningful alternative. Among walks of 300 to 800 m, 63% of those from frequent stops and 55% of those from stations have no shadier alternative, and among walks under 300 m, the share exceeds 85%. Walks from stations gain more than walks from frequent stops at every length. Stations lie in denser and taller parts of the city, where a parallel street in building shade is usually close.

The gain depends strongly on the time of day (@fig-hour). At 8:00, the shadiest route avoids 27% to 28% of the sun, because low sun casts long shadows across the streets. Around 13:00 and 14:00, when the sun is highest, the reduction falls to between 3% and 10%. It rises again in the late afternoon to between 13% and 21% at 17:00. The two days follow the same pattern.

![Mean sun reduction of the shadiest route by hour for walks of 300 to 800 m. Solid lines show June 24 and dashed lines July 29, 2025.](figures/fig6.png){#fig-hour width=100%}

Large gains concentrate at a few stations (@tbl-stations). Among the 65 rapid-transit stations with at least 50 walks of 300 to 800 m, walks from Broad–Spring Garden on the B line avoid 56% of their sun, because the shadiest route simply crosses to the shaded side of Broad Street. At Front–Girard and Huntingdon on the L line, the shadiest route follows the elevated line on the side where its shadow falls, and at Wyndmoor on Regional Rail, it follows tree-lined residential streets. At the other end, every walk from Chestnut Hill East, Airport Terminal A and NRG Station lacks a shadier alternative.

| Station | Line | Walks per day | Sun share (%) | Sun reduction (%) | No shadier alternative (%) |
|:-----------------|:-----------|--------:|--------:|---------:|------------:|
| Broad–Spring Garden | B | 297 | 66 | 56.0 | 0 |
| Front–Girard | L | 139 | 68 | 38.7 | 20 |
| Huntingdon | L | 1,658 | 73 | 37.8 | 20 |
| Wyndmoor | Regional Rail | 51 | 65 | 27.0 | 22 |
| Lombard–South | B | 2,021 | 55 | 26.9 | 19 |
| Chestnut Hill East | Regional Rail | 53 | 30 | 0.0 | 100 |
| Airport Terminal A | Regional Rail | 142 | 76 | 0.0 | 100 |
| NRG Station | B | 125 | 68 | 0.0 | 100 |

: Rapid-transit stations with the largest and smallest sun reductions for walks of 300 to 800 m at 15:00. {#tbl-stations}

## Where shade can be found

@fig-city shows the shade and heat of every sidewalk at 15:00 on June 24. Shade concentrates in Center City, where tall buildings shade most streets, and in the wooded Northwest. The rowhouse blocks of North, South and West Philadelphia and the low-rise Northeast are largely sunlit. The UTCI map shows the same contrast. At this hour, 70% of the sidewalk length exceeds 44 °C and 26% reaches extreme heat stress, while the cooler sidewalks lie in the high-rise core and along wooded park paths.

![Sidewalk shade and heat at 15:00 on June 24, 2025. (a) Share of each sidewalk segment in shade. (b) Mean UTCI of each segment.](figures/fig5.png){#fig-city width=100%}

As shown in @fig-clusters, the grid clusters divide the city into three types, whose profiles are listed in @tbl-clusters. The largest cluster, sunny with no cooler option, holds 322 of the 510 cells. Its walks are 80% sunlit and 86% of them have no shadier alternative. A cluster of 51 cells where sun is avoidable lies mainly in and around Center City and in parts of South and West Philadelphia. Here, the shadiest route removes a quarter of the sun, and only 23% of walks have no alternative. The remaining 137 cells fall in between.

![Clusters of 500 m grid cells based on walks of 300 to 800 m from frequent stops. (a) Cluster of each cell. (b) Building height, (c) canopy cover and (d) sidewalk density of the cells in each cluster. Boxes show the interquartile range and whiskers extend to 1.5 times that range.](figures/fig7.png){#fig-clusters width=100%}

| Cluster | Cells | Sun share (%) | Sun reduction (%) | No shadier alternative (%) | Building height (m) | Canopy cover (%) | Sidewalk density (km per km²) |
|:-----------------|-----:|------:|-------:|--------:|-------:|-------:|--------:|
| Sunny, no cooler option | 322 | 80 | 1.6 | 86 | 7.6 | 9.3 | 31 |
| Sunny but avoidable | 51 | 66 | 25.3 | 23 | 9.1 | 7.0 | 44 |
| Some cooler options | 137 | 74 | 9.1 | 47 | 7.9 | 9.3 | 34 |

: Profiles of the three clusters of grid cells. Indicators are means over cells, and building height, canopy cover and sidewalk density are medians. {#tbl-clusters}

Sidewalk density is the strongest correlate of whether sun can be avoided. Across cells, its Spearman correlation is 0.42 with sun reduction and −0.36 with the share of walks without a shadier alternative. Building height mainly sets how sunny a walk is in the first place, with a correlation of −0.47 with sun share, and is only weakly related to sun reduction, at 0.24. Canopy cover lowers the sun share, with a correlation of −0.25, but is slightly negatively related to sun reduction. Leafy areas start shadier, but their sparse and curving street networks rarely offer a second route.

## Heat exposure and the coolest walk

Shade lowers UTCI by several degrees but does not make the walk comfortable. At 15:00 on June 24, the median UTCI of sunlit sidewalks was 45.9 °C, close to the threshold of extreme heat stress, against 41.3 °C in building shade and 40.6 °C in tree shade (@fig-utci-hour). Tree shade stays within 0.4 °C of building shade in the morning and is up to 0.7 °C cooler in the afternoon. A tree shades the ground beneath it as well as the pedestrian, while a building-shaded street still receives long-wave radiation from walls and pavement that stood in the sun earlier in the day. Even building shade stays in the range of very strong heat stress from 10:00 to 17:00 on June 24. July 29 was cooler by 1.2 to 1.7 °C in each class at 15:00.

![Median UTCI of sidewalk sample points in the sun, in tree shade and in building shade by hour on (a) June 24 and (b) July 29, 2025. Shaded bands mark the UTCI heat-stress categories.](figures/fig9.png){#fig-utci-hour width=100%}

The heat map in @fig-utci-map shows that UTCI also varies within each shade class. Sunlit sidewalks next to sunlit walls and wide asphalt surfaces are the hottest, while sunlit paths in parks and along the rivers are several degrees cooler. These differences are invisible to a cost based on shade classes.

![UTCI at pedestrian height between University City and Center City at 15:00 on June 24, 2025.](figures/fig10.png){#fig-utci-map width=100%}

The coolest route makes use of these differences (@tbl-heat). For walks of 300 to 800 m, it lowers the mean UTCI by 0.54 °C for walks from frequent stops and by 0.72 °C for walks from stations, against 0.40 and 0.58 °C for the shadiest route. It shortens the distance walked under extreme heat stress by 28% and 32%, against 16% and 22% for the shadiest route, at a mean detour of 0.70% and 0.79%. For 77% and 71% of these walks, the coolest and the shadiest routes are the same. The gain is small on average and uneven. For walks of 300 to 800 m from frequent stops, half of the coolest routes are less than 0.1 °C cooler than the shortest route, while 37% are at least 0.5 °C cooler.

| Origin | Walk length (m) | Mean UTCI, shortest (°C) | Extreme heat, shortest (m) | Lower UTCI, shadiest (°C) | Lower UTCI, coolest (°C) | Detour, shadiest (%) | Detour, coolest (%) | Less extreme heat, shadiest (%) | Less extreme heat, coolest (%) | Coolest same as shadiest (%) |
|:----------|:---------|-----:|-----:|-----:|-----:|-----:|-----:|-----:|------:|-----:|
| Frequent stop | under 300 | 44.2 | 33 | 0.18 | 0.25 | 0.14 | 0.31 | 6 | 12 | 93 |
| Frequent stop | 300 to 800 | 44.1 | 100 | 0.40 | 0.54 | 0.37 | 0.70 | 16 | 28 | 77 |
| Frequent stop | 800 to 1,200 | 44.1 | 195 | 0.40 | 0.59 | 0.42 | 0.92 | 16 | 36 | 60 |
| Station | under 300 | 43.6 | 38 | 0.22 | 0.29 | 0.20 | 0.38 | 9 | 13 | 92 |
| Station | 300 to 800 | 43.8 | 104 | 0.58 | 0.72 | 0.48 | 0.79 | 22 | 32 | 71 |
| Station | 800 to 1,200 | 43.8 | 187 | 0.65 | 0.79 | 0.45 | 0.87 | 22 | 32 | 55 |

: Heat exposure of the shortest, shadiest and coolest routes by origin and walk length at 15:00, with both days pooled. Changes are relative to the shortest route, and extreme heat is the length with a UTCI of at least 46 °C. {#tbl-heat}

The benefit of choosing the coolest route follows the sun. Across all walk lengths on June 24, it is largest in the morning, with a UTCI reduction of 0.82 °C at 9:00, smallest in the early afternoon, with 0.33 °C at 14:00, and smaller still in the evening, with 0.13 °C at 19:00, when low solar irradiance narrows the thermal gap between sun and shade.

@fig-frontier explains why the coolest route is cooler. With the shade weight fixed at values from 0.05 to 0.6, it compares the mean detour and the mean UTCI reduction of three costs. At the same detour, the UTCI cost cools walks by 12% to 14% more than the shade cost. Counting tree shade as fully equal to building shade improves the shade cost by only about 1%. Most of the advantage of the UTCI cost therefore comes from differences within each shade class, such as a sunlit sidewalk beside a hot wall compared with a sunlit path beside a lawn.

![Mean detour and mean UTCI reduction of walks of at least 300 m at 15:00, with both days pooled, under the shade cost, the shade cost with tree shade weighted as building shade and the UTCI cost, for fixed shade weights from 0.05 to 0.6.](figures/fig11.png){#fig-frontier width=100%}

@fig-walk follows one walk in detail, from 36th Street Portal station in University City to a home 1.1 km away at 15:00 on June 24. The shortest route runs along sunlit streets with a mean UTCI of 45.1 °C and spends 597 m under extreme heat stress. The coolest route is 2.3% longer, follows a parallel street to the north and has a mean UTCI of 42.3 °C with 129 m under extreme heat stress.

![One walk from 36th Street Portal station at 15:00 on June 24, 2025. (a) Shortest and coolest routes to one home. (b) UTCI along each route. UTCI is shown as a running mean over 20 m.](figures/fig8.png){#fig-walk width=100%}

## Indoor passages in University City

As @fig-indoor illustrates, opening buildings adds a modest amount of shade without lengthening walks, and @tbl-indoor gives the full set of measures. When all mapped buildings are open, 23% of shadiest campus walks and 21% of shadiest station walks pass through at least one building, and the sun avoided rises from 10.6% to 12.5% for campus walks and from 15.9% to 18.2% for station walks. Opening only the buildings that do not require a Penn identification card has a much smaller effect and sends 4% to 6% of shadiest routes indoors. With all mapped buildings open, its mean over walks that pass through buildings is between −0.0002 and 0.0002, because the length saved is close to zero and in some walks negative. Indoor routes are used mainly when they lie on the way, and walks of 800 to 1,200 m use them 2.4 to 3.0 times as often as walks of 300 to 800 m.

![Indoor passages under three access scenarios in University City at 15:00. (a) Sun avoided compared with the shortest outdoor route. (b) Share of shadiest routes that pass through buildings.](figures/fig12.png){#fig-indoor width=100%}

| Sample | Scenario | Walks | Routes through buildings (%) | Sun avoided (%) | Weighted exposure reduction (%) | Length change (%) |
|:------|:-------------------|-----:|---------:|-------:|-----------:|--------:|
| Campus | Outdoor only | 3,000 | 0.0 | 10.6 | 1.3 | 0.7 |
| Campus | Buildings without Penn card | 3,000 | 5.7 | 11.6 | 1.8 | 0.5 |
| Campus | All mapped buildings | 3,000 | 22.7 | 12.5 | 2.3 | 0.5 |
| Station | Outdoor only | 5,204 | 0.0 | 15.9 | 1.7 | 1.0 |
| Station | Buildings without Penn card | 5,204 | 3.6 | 16.6 | 2.0 | 0.9 |
| Station | All mapped buildings | 5,204 | 21.3 | 18.2 | 2.7 | 0.7 |

: Effect of indoor passages on campus and station walks in University City at 15:00. All changes are relative to the shortest outdoor route. {#tbl-indoor}

# Discussion

Choosing a different route removes about a tenth of the sun on the walk home from transit for a detour of well under 1%. Around metro stations in Dubai, Wen et al. (2025) found a similar reduction of 8.8%, but their shadiest paths were 1.3% longer, about three times the detour found here. Buo et al. (2026) found cooler alternatives for more than 70% of trips on a university campus, whereas fewer than half of the walks from transit in Philadelphia have a shadier alternative. Campus networks, with paths across lawns and courtyards, offer more parallel options than a city street grid, which helps explain the difference. A citywide sample of everyday walks therefore gives a more conservative estimate of what route choice can achieve than studies of a station area or a campus.

The spatial pattern supports the role of street geometry described by Wolf et al. (2025), who showed that a regular grid with uniform building heights offers no benefit to walkers who seek shade. The rowhouse grid that covers most of Philadelphia comes close to this case, and much of the cluster in which no cooler street exists lies in such neighborhoods. Shade becomes avoidable where building heights vary and sidewalks are dense, mainly around Center City and the rapid-transit stations. The time of day adds a second control, and the small benefit around midday is consistent with the diurnal limits of route-induced heat-exposure reduction reported for Shenzhen (Xie et al., 2027).

The comparison of costs bears on how shade should be valued. The shade cost of Wen et al. (2025) was developed for the arid climate of Dubai and counts tree shade as half as valuable as building shade, and in the experiments of Melnikov et al. (2022), pedestrians also responded more strongly to building shadows than to tree shadows. In the heat model of this study, tree shade is at least as cool as building shade in the afternoon, which agrees with the low transmissivity of foliated crowns measured by Konarska et al. (2014). A cost that values trees less than buildings therefore understates their benefit in a humid city. A cost based on a thermal index, as in the radiant-temperature routing of Buo et al. (2026), also captures the differences in heat within each shade class and finds cooler routes at the same detour.

The Indoor Contribution Index was proposed to measure how much indoor passages improve both thermal comfort and walking efficiency (Wen et al., 2025). In University City, passages improve the first but not the second, so the index stays near zero, and their value depends on public access to buildings more than on the layout of the network.

For planning, the small size of the gain shifts attention from routing to the provision of shade. Even building shade remains under very strong heat stress for most of a hot afternoon, so the walk home becomes substantially cooler only where shade is added on the streets that people already use. The station walks without a shadier alternative and the large sunny cluster identified here are candidates for street trees, awnings and shelters. Shade-aware navigation can complement such investment in the morning and late afternoon, when the choice of route matters most.

The study has several limitations, which fall into two groups. The first concerns the environmental inputs. Air temperature, humidity and wind are uniform across the city because a single ERA5 cell covers it, so the heat model captures differences in radiation but not local differences in air temperature or ventilation. Only two hot and clear days are modeled, and cloudy or milder days would show smaller differences between sun and shade. The trees come from leaf-off LiDAR and a 2018 canopy mask with a fixed transmissivity, so recent plantings and losses are missing.

The second group concerns the network and the assumptions about behavior. The sidewalk network lacks most park and campus paths outside University City, which understates the alternatives in parks. Indoor passages are assumed to be open and air-conditioned. Finally, the share of walks with no shadier alternative does not distinguish between a network with no cooler street and a cooler street that the cost function judges not worth the detour, and the routes describe what the network allows rather than what pedestrians choose. Future work could model more days and cloud conditions, test scenarios of new street trees on the cells and corridors identified here, and compare modeled routes with observed walking paths.

# Conclusion

This study modeled sun, shade and heat on the full sidewalk network of Philadelphia and compared the shortest, shadiest and coolest routes for the walk home from transit. Route choice removes about a tenth of the sun and about half a degree of UTCI at almost no extra distance, but more than half of the walks have no shadier alternative, mostly in the low-rise grid that covers most of the city. A cost based on a thermal index finds cooler routes than a cost based on shade classes. Route choice is therefore a useful but small complement to the provision of shade, and the locations without a cooler alternative indicate where new shade would help most.

# Data and code availability {.unnumbered}

The code, parameters and result tables are available at <https://github.com/DOGZzl1xy/shade-or-shortcut>. The repository documents every step of the analysis and the sources and download dates of all inputs. The story, an interactive route tool and a city map are published at <https://dogzzl1xy.github.io/shade-or-shortcut/>. All input data are public and can be downloaded from the providers listed in @tbl-data. The entrances and indoor passages mapped for this study are included in the repository.

# References {.unnumbered}

```{=typst}
#set par(hanging-indent: 1.5em, justify: false)
```

::: {#refs-list}

Bröde, P., Fiala, D., Błażejczyk, K., Holmér, I., Jendritzky, G., Kampmann, B., Tinz, B., & Havenith, G. (2012). Deriving the operational procedure for the Universal Thermal Climate Index (UTCI). *International Journal of Biometeorology, 56*(3), 481–494. https://doi.org/10.1007/s00484-011-0454-1

Buo, I., Khan, W. H., Crabtree, E., Emmott, F., Hariyani, D., & Middel, A. (2026). Cool routes: Real-time human thermal exposure routing. *Building and Environment, 298*, 114622.

Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. *Numerische Mathematik, 1*, 269–271. https://doi.org/10.1007/BF01386390

Hersbach, H., Bell, B., Berrisford, P., Hirahara, S., Horányi, A., Muñoz-Sabater, J., et al. (2020). The ERA5 global reanalysis. *Quarterly Journal of the Royal Meteorological Society, 146*(730), 1999–2049. https://doi.org/10.1002/qj.3803

Jendritzky, G., de Dear, R., & Havenith, G. (2012). UTCI. Why another thermal index? *International Journal of Biometeorology, 56*(3), 421–428. https://doi.org/10.1007/s00484-011-0513-7

Kamath, H. G., Sudharsan, N., Singh, M., Wallenberg, N., Lindberg, F., & Niyogi, D. (2026). SOLWEIG-GPU: GPU-accelerated thermal comfort modeling framework for urban digital twins. *Journal of Open Source Software, 11*(118), 9535. https://doi.org/10.21105/joss.09535

Konarska, J., Lindberg, F., Larsson, A., Thorsson, S., & Holmer, B. (2014). Transmissivity of solar radiation through crowns of single urban trees. Application for outdoor thermal comfort modelling. *Theoretical and Applied Climatology, 117*(3), 363–376. https://doi.org/10.1007/s00704-013-1000-3

Lindberg, F., & Grimmond, C. S. B. (2011). The influence of vegetation and building morphology on shadow patterns and mean radiant temperatures in urban areas. Model development and evaluation. *Theoretical and Applied Climatology, 105*(3), 311–323. https://doi.org/10.1007/s00704-010-0382-8

Lindberg, F., Holmer, B., & Thorsson, S. (2008). SOLWEIG 1.0. Modelling spatial variations of 3D radiant fluxes and mean radiant temperature in complex urban settings. *International Journal of Biometeorology, 52*(7), 697–713. https://doi.org/10.1007/s00484-008-0162-7

Melnikov, V. R., Christopoulos, G. I., Krzhizhanovskaya, V. V., Lees, M. H., & Sloot, P. M. A. (2022). Behavioural thermal regulation explains pedestrian path choices in hot urban environments. *Scientific Reports, 12*, 2441. https://doi.org/10.1038/s41598-022-06383-5

Middel, A., & Krayenhoff, E. S. (2019). Micrometeorological determinants of pedestrian thermal exposure during record-breaking heat in Tempe, Arizona. Introducing the MaRTy observational platform. *Science of the Total Environment, 687*, 137–151. https://doi.org/10.1016/j.scitotenv.2019.06.085

Wen, J., Abuhani, D. A., Mazzarello, M., Duarte, F., Norford, L., Xu, R., Wong, N. H., & Ratti, C. (2025). Walking smart in the heat. A dynamic shade-oriented pathfinding approach to enhance pedestrian comfort in arid cities. *Computers, Environment and Urban Systems, 122*, 102337.

Wolf, H., Vierø, A. R., & Szell, M. (2025). CoolWalks for active mobility in urban street networks. *Scientific Reports, 15*, 14911. https://doi.org/10.1038/s41598-025-97200-2

Xie, X., Yang, S., Liu, X., & Gou, Z. (2027). From solar avoidance to thermal safety. Route-induced heat-exposure reduction and its diurnal limits in Shenzhen's CBD. *Building and Environment, 307*, 115410.

:::
