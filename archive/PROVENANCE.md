# Provenance

World Bank Indicators API v2, source 2 (World Development Indicators), retrieved 27 December 2026 with User-Agent `DataHub (+https://datahub.io)`. Responses are kept unchanged, gzipped:

- `SP.POP.TOTL.MA.ZS.json.gz`: https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL.MA.ZS?format=json&per_page=30000&source=2
- `SP.POP.TOTL.MA.ZS.metadata.json.gz`: https://api.worldbank.org/v2/sources/2/series/SP.POP.TOTL.MA.ZS/metadata?format=json
- `SP.POP.TOTL.FE.ZS.json.gz`: https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL.FE.ZS?format=json&per_page=30000&source=2
- `SP.POP.TOTL.FE.ZS.metadata.json.gz`: https://api.worldbank.org/v2/sources/2/series/SP.POP.TOTL.FE.ZS/metadata?format=json
- `countries.json.gz`: https://api.worldbank.org/v2/country/all?format=json&per_page=500 (tells countries from groups)

Licence: each series' own metadata says "License_Type: CC BY-4.0" and "License_URL: https://datacatalog.worldbank.org/public-licenses#cc-by". `scripts/build.py` stops if that changes.

Original producers, from the metadata: UN Population Division, World Population Prospects; World Bank staff estimates.

Changes made: two shares put side by side in one row per place and year, rounded to two decimals; men per 100 women worked out from the unrounded shares, to one decimal; countries and groups in separate files; years with no figure left out. The monthly job replaces these files when the data changes.
