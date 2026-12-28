# Reproduce the decision figures

[Project map](../README.md) · [Brief](../output/pdf/Air-capture.pdf) · [Calculator](../output/air-cost.html) · [Laboratory request](../proposal/REQUEST.md)

Start with an extracted copy of the study. The small checks below operate on supplied ledgers. Run them from the directory containing this folder. Keep the original files unchanged for comparison. Python 3.10 or newer is needed. No accounts, network requests, browser extensions or active experiment are needed to view the outputs.

## Three independent entry points

1. Open the HTML file directly in a modern browser. Its 240 histories are embedded. Change the electricity price from $12 to $4/MWh, keeping the $210.68/kW pump cost. Response 7269 with fresh foil changes from $11.36 to $6.36/t for the costliest record. Select 400 ppm with 70% capacity to get $7.18, then the light insert to get $6.50. CSV export preserves the selected cases and pricing inputs. Failed gas cases have no bill. The buttons for higher costs and omitted pump capital reset several price assumptions as labeled. Use the pump input alone to isolate that expense.
2. Inspect [the procurement ledger](../purchase/envelope.csv) and [the heat bound](../pinch/verified.csv). The calculator does not apply speculative heat-recovery credits. The bounds are a separate theoretical exercise.
3. For thermal coupons use [the heat interval form and scoring rule](../pinch/MATCH.md). For the proposed sorption trials use the blank [sample sheet](../assay/samples.csv) and the [separate paired-trial definitions](../proposal/DATA.md). The synthetic example is a software fixture. Keep measurements outside this directory and report all failed observations.

## Rebuild selected results

```sh
python3 -B assay/response.py
python3 -B skin/response_skin.py
python3 -B purchase/allowance.py
python3 -B purchase/reuse.py
python3 -B pinch/certificate.py
python3 -B office/build.py
python3 -B office/brief.py
```

All but the final command use the Python standard library and the saved study outputs. The PDF renderer uses ReportLab and licensed local TrueType fonts. Supply Arial Unicode, Arial Bold, Georgia, Georgia Bold and Georgia Italic as .ttf files with those names under the folder named by RGW_FONTS. The default is /System/Library/Fonts/Supplemental. No font files are distributed separately. A prebuilt PDF is included.

- [build.py](build.py) checks common keys, prices, energy and 16 distinct year/rate pairs per group. The browser recalculates prices, effective calendar or cycle life, emissions from electricity, heat capacity charges and residual quotation limits at unchanged operation. It does not rerun the bed, change weather or certify emissions. Some controls are unavailable for response 6532 because only its original panel is archived.
- [brief.py](brief.py) draws plots from annual histories and reads the foil, heat purchase and temperature bounds directly. Other figures and prose are a reviewed snapshot. Revisit them manually after changing assumptions. Rendered values are rounded.
- [The annual model](../thermal/RESULTS.md), [material screening](../materials/README.md), [foil](../foil/README.md), [light insert](../skin/README.md) and [temperature analysis](../pinch/README.md) specify the longer reproductions. Follow each directory's working-directory instructions, especially the relative resin and weather inputs. C++17, NumPy and SciPy are needed for parts of the workflow. [Real-fluid reference](../physics/fluids.py) and [compressor states](../recovery/stage.py) use CoolProp 7.2.0. The archived state tables suffice for price checks.
- Source attribution and restrictions are in [resin measurements](../amine/MODEL.md), [weather](../climate/README.md), [hourly histories](../relay/sources.csv) and [energy market](../market/README.md). External archives and separate third-party rights remain with their owners. Obtain original inputs as specified before refitting. Validate the intended lot and rights for any commercial application.

The numbers report calculations and engineering hypotheses. Verification of a saved ledger is distinct from independent technical review, measured performance and climate impact.
