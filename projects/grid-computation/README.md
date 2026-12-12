# When does a faster grid calculation help?

A study may be slowed down by preparation, failed cases or checking work. Compare the full cost of reaching a usable answer on a public synthetic workload. [A published GPU comparison](https://arxiv.org/html/2611.03012v1#S7) and [LightSim2Grid's solver documentation](https://lightsim2grid.readthedocs.io/en/latest/solvers.html) provide starting points.

First identify a bottleneck a maintainer or study team recognizes. Match tolerances, starting states, physical constraints and case coverage. Include any retries and independent residual checks. If a tuned baseline wins, preserve that result. Record any verified change in the studies people can complete separately from runtime.

[Back to RGW projects](../GLOBAL.md)
