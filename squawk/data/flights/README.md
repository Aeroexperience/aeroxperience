# Real flight data for the Squawk flight planner

Built from the [Virtual Radar Server standing data](https://github.com/vradarserver/standing-data)
(CC0 1.0, public domain). Plane spotters build it from live ADS-B and ACARS, and it's updated weekly.
It lists which airline flight numbers fly which routes. It does not say which aircraft type
flies them today, so Squawk links each flight to FlightAware to check.

Rebuild:

    git clone --depth 1 https://github.com/vradarserver/standing-data.git
    python3 ../../tools/make_routes.py standing-data .
