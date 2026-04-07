---
title: "Signal"
description: "A computational biology platform. Built in the open. Coming."
---

{{< typeit tag=h2 speed=80 lifeLike=true loop=false >}}
Biology doesn't care if you prefer the bench.
{{< /typeit >}}

{{< lead >}}
Phosphorylation doesn't pause for wet-lab throughput. Kinase networks don't wait for manual annotation. This platform
brings time-series PTM data, network inference, and dynamical modelling under one roof — not as convenience tools, but
as computational infrastructure for the way signalling actually works.
{{< /lead >}}

{{< badge >}}Under Construction{{< /badge >}}

{{< alert icon="triangle-exclamation" cardColor="#1a1a2e" textColor="#e0e0e0" >}}
This platform is being built in public. The tools exist. The database is being assembled. The page is not ready. The
science is.
{{< /alert >}}

---

<!-- REPLACE src with actual screenshots when available -->
{{< gallery >}}
{{< figure src="img/tool-pynetworkin.png" class="grid-w33" alt="PyNetworKIN" caption="**PyNetworKIN** — Kinase-substrate
network inference, resurrected from the original NetworKIN architecture and rebuilt for the modern proteomics era." >}}
{{< figure src="img/tool-ptmdb.png" class="grid-w33" alt="PTM-TimeSeries DB" caption="**PTM-TimeSeries DB** — The first
structured, queryable database of post-translational modification dynamics across time. Not snapshots.
Trajectories." >}}
{{< figure src="img/tool-phospho.png" class="grid-w33" alt="Phospho Modelling" caption="**Phospho Modelling** —
ODE-based phosphorylation dynamics with parameter estimation. Signalling as a system of equations, not a list of
interactions." >}}
{{< /gallery >}}

---

{{< lead >}}
Watch what it looks like when phosphorylation is treated as a dynamical system.
{{< /lead >}}

<!-- ============================================================ -->
<!-- VIDEO EMBED: Replace the youtubeLite id below with your demo -->
<!-- ============================================================ -->
{{< youtubeLite id="REPLACE_WITH_VIDEO_ID" label="Platform Demo" >}}

---

> Computation is not a service biology hired. It is what biology became when it needed to see itself clearly — when the
> molecules were too many, the timescales too compressed, the interactions too entangled for any other language. The
> equations were always there, implicit in every cascade, every feedback loop, every signal that had to decide what to
> become. We are not adding mathematics to biology. We are uncovering the mathematics it was already doing.

---

{{< timeline >}}

{{< timelineItem icon="code" header="PyNetworKIN" badge="Available Now" subheader="Kinase-substrate network inference
engine" >}}
Modernised Python implementation of the NetworKIN algorithm. Predict kinase-substrate relationships from
phosphoproteomics data with context-aware scoring.
{{< /timelineItem >}}

{{< timelineItem icon="database" header="PTM-TimeSeries Database" badge="In Progress" subheader="First structured PTM
time-series resource" >}}
Curated, queryable database of post-translational modification dynamics. Time-resolved phosphorylation profiles across
experimental conditions.
{{< /timelineItem >}}

{{< timelineItem icon="chart-bar" header="Phosphorylation ODE Suite" badge="Coming Soon" subheader="Dynamical modelling
of signalling cascades" >}}
Ordinary differential equation framework for phosphorylation dynamics. Fit parameters to data. Simulate perturbations.
Understand, not just describe.
{{< /timelineItem >}}

{{< timelineItem icon="rocket" header="Full Platform Launch" badge="2025" subheader="Signal goes live" >}}
Unified interface. Integrated workflows. A computational biology platform that takes signalling seriously as a physical
phenomenon.
{{< /timelineItem >}}

{{< /timeline >}}

---

{{< github repo="bibymaths/pynetworkin" showThumbnail=true >}}

---

*The signal was always there. We're just building the instrument.*
