# Tour Climbs 2027 for Tronbyt

The ten biggest climbs of the 2027 Tour de France on your Tronbyt display.
A rider goes up the real profile, colored by gradient, with a countdown to the
day the race climbs it.

![All ten climbs](climbs.png)

![Preview](preview.gif)

## Install

1. Download [tour_climbs.zip](https://github.com/Harv3yUpdyk3/tour-climbs-2027/raw/main/tour_climbs.zip).
2. Upload it as a custom app on your Tronbyt server.
3. Add **Tour Climbs 2027** to your display. No account or key is needed.

In the settings, show all ten climbs, just the Alps and Jura, just the Pyrenees,
or the next one on the Tour. To choose your own, pick **Only the ones I check**
and tick the climbs you want. Made for 64x32 displays.

## The climbs

| Date | Stage | Climbs |
|---|---|---|
| Jul 11 | 9 | Grand Colombier |
| Jul 14 | 11 | Colombière, Col du Pré, Bisanne |
| Jul 17 | 14 | Lusette |
| Jul 22 | 18 | Soulor, Tourmalet, Portet |
| Jul 23 | 19 | Burdincurutcheta, Soudet |

These are the climbs that gain more than 800 m. Colors go by the average
gradient of each kilometer: green under 6%, yellow 6-7%, orange 8-9%, red 10%
and up.

## Where the data comes from

Lengths, average gradients and dates are the published route figures. Profiles
were measured along the road, from the side the Tour climbs. A single kilometer
can be off by a percent or so.

- Roads: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), via [Overture Maps](https://overturemaps.org), under the ODbL
- Heights: [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/)

`app/` is the app, and `source/` has the scripts that made the profiles.

This is an unofficial hobby project, not connected to or endorsed by the Tour
de France or its organizer.
