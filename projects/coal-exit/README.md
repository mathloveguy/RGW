# Coal exit outside the US

This project asks which coal-power decisions elsewhere fix the most CO2, and what outside evidence could add. It started on 2 January 2027. The United States makes about 7% of the world's coal power, and [power plans](../power-plans/) already covers it.

Everything here is AI work from public pages. The last column says which studies a second AI model has checked. No expert has reviewed it, nobody was contacted, and nothing was sent.

| Study | Main result | Check |
|---|---|---|
| [Korea](korea/README.md) | The December 2026 roadmap plans to close all 60 coal units by 2040, with up to nine kept in reserve, but we found no yearly limit on coal use. The same closing dates fit very different totals: 873 to 1,795 Mt of CO2 in four illustrations. On our assumptions the power sector's 2030 target leaves coal plants a running rate of about 29-33%, against 49% in 2025. The 11th plan itself counts on 39%. | [Recomputed](korea/CHECK.md), [sources audited](korea/AUDIT.md) |
| [Limits in a gas shock](LIMITS.md) | The Netherlands, Japan and Korea each lifted a limit on running coal plants when gas ran short. A release rule with a size set beforehand has weak to moderate support. The cases are few and unlike each other, and limits that survived were not searched for systematically. | [Sources audited](LIMITS_CHECK.md) |
| [World decisions in 2027](world/README.md) | China and India hold the most tonnes. Korea's plan has the clearest 2027 window. Indian state procurement cases are among the most open to outside evidence. | [Checked](world/CHECK.md) |
| [Indian state procurement](india/README.md) | No case was found where a purchase is clearly above published need and that need is still open before a regulator. Gujarat's planned 4,000 MW tender has the largest gap: 3,153 MW above the additional need in the central study of June 2026, but we could not confirm that it is live. Madhya Pradesh's regulator approved 2,800 MW in principle on 31 December 2026 but said supply dates must match demand; 800 MW is planned earlier than the study needs it, and the bid documents are still pending. [Two cases in detail](india/TWO_CASES.md). | [Checked](india/CHECK.md) |
| [India's national coal target](india/NATIONAL_TARGET.md) | The March 2026 national plan does not settle whether more coal is needed, because it takes most of its coal as given. Plants that are installed, under construction or awarded add up to its 2031-32 figure of 291 GW, and lower demand leaves coal unchanged. About 39 GW of the plan's coal had not started construction; its model may have chosen some or all of the last 24 GW. No published study was found behind the 150 GW of new coal that a senior official said may be needed. Of the plants awarded by early 2026, most [appear to be moving ahead](india/UNSTARTED.md): of 20 GW we could name, about 4 GW had neither a confirmed start nor a buyer we could find. We inferred which plants are on the list. | [Checked](india/CHECK.md) |

## Next step

Korea's draft plan is promised for early to mid January 2027. Read it first. Look for yearly coal and gas output, unit dates, and the reserve's hour limit, then rerun [korea/model.py](korea/model.py). Routes for comment are in [korea/STATUS.md](korea/STATUS.md).
