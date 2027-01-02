# Coal exit outside the US

This project asks which coal-power decisions elsewhere fix the most CO2, and what outside evidence could add. It started on 2 January 2027. The United States makes about 7% of the world's coal power, and [power plans](../power-plans/) already covers it.

Everything here is AI work from public pages, with separate AI checks. No expert has reviewed it, nobody was contacted, and nothing was sent.

| Study | Main result | Check |
|---|---|---|
| [Korea](korea/README.md) | The December 2026 roadmap closes all 60 coal units by 2040 but sets no yearly limit on coal use. The same closing dates fit very different totals: 873 to 1,795 Mt of CO2 in four illustrations. The sector's 2030 target already needs coal plants near 29-39% of capacity, against 49% in 2025. | [Recomputed](korea/CHECK.md), [sources audited](korea/AUDIT.md) |
| [Limits in a gas shock](LIMITS.md) | The Netherlands, Japan and Korea each lifted a limit on running coal plants when gas ran short. A release rule set beforehand, with a fixed size, has the best support. The cases are few and unlike each other. | [Sources audited](LIMITS_CHECK.md) |
| [World decisions in 2027](world/README.md) | China and India hold the most tonnes. Indian state procurement cases and Korea's plan are among the most open to outside evidence. | [Checked](world/CHECK.md) |
| [Indian state procurement](india/README.md) | INDIA_LINE | Not yet checked by a second model |

## Next step

Korea's draft plan is promised for early to mid January 2027. Read it first. Look for yearly coal and gas output, unit dates, and the reserve's hour limit, then rerun [korea/model.py](korea/model.py). Routes for comment are in [korea/STATUS.md](korea/STATUS.md).
