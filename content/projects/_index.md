---
title: ""
date: 2026-04-04
---

## Modelling & Simulation

### PhosKinTime

Python package for analyzing proteomics data, including time-course modelling and visualization.

[PyPI](https://pypi.org/project/phoskintime/)&nbsp;|&nbsp;|[GitHub](https://github.com/bibymaths/phoskintime)
&nbsp;|&nbsp;[Docs](https://bibymaths.github.io/phoskintime/)
&nbsp;|&nbsp;<a href="https://doi.org/10.5281/zenodo.15351017"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.15351017.svg" height="20" /></a>
  
---

### PhosCrosstalk

Systems-level phospho-network ODE modelling framework integrating PTM crosstalk, kinase?substrate networks, and
phosphosite time-series with multi?objective evolutionary optimisation.

[GitHub](https://github.com/bibymaths/phoscrosstalk)

---

### Pharmacokinetic Modeling

Built an SBML-based ODE model of Tirzepatide to study how the drug is absorbed, distributed, and processed in the body.

[GitHub](https://github.com/bibymaths/tirzepatide-model)
&nbsp;|&nbsp;<a href="https://doi.org/10.5281/zenodo.14976788"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.14976788.svg" height="20" /></a>

---

### Hsp90 smFRET Analysis Pipeline

Single-molecule FRET kinetic modelling with multistart optimisation, bootstrapping, and sensitivity analysis.

[GitHub](https://github.com/bibymaths/hsp90-smFRET-model)

---

### CasTuner (Python Port)

Reproducible modelling of CRISPR/Cas-based repression?derepression gene-tuning dynamics.

[GitHub](https://github.com/bibymaths/CasTuner)

---

### PhosphoVelocity

Bayesian phosphosite velocity modelling pipeline for LC?MS/MS time-course phosphoproteomics, reconstructing latent
trajectories and phosphorylation ?velocity? to infer kinase activity dynamics.

[Docs](https://bibymaths.github.io/phospho-velocity/)

---

### acthermal_tumor

High-performance JAX-based simulator for the non?isothermal Allen?Cahn tumour growth model, coupling tumour cells,
temperature, and nutrient dynamics with spectral or finite?difference solvers.

[PyPI](https://pypi.org/project/acthermal-tumor/)&nbsp;|&nbsp;
[GitHub](https://github.com/bibymaths/acthermal_tumor)

---

## Pipelines & Workflows

### SARS-CoV-2 lineage reconstruction

Nextflow-powered pipeline for SARS-CoV-2 genome reconstruction.

[GitHub](https://github.com/bibymaths/nf-illumina2lineage)
&nbsp;|&nbsp;[Docs](https://bibymaths.github.io/nf-illumina2lineage/)
&nbsp;|&nbsp;<a href="https://doi.org/10.5281/zenodo.15376065"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.15376065.svg" height="20" /></a>

---

### Genome Read Mapping and Annotation

Snakemake pipeline for matching sequencing reads to a reference genome and annotating genomic features.

[GitHub](https://github.com/bibymaths/grmap)&nbsp;|&nbsp;[Docs](https://bibymaths.github.io/grmap/)
&nbsp;|&nbsp;<a href="https://doi.org/10.5281/zenodo.15390190"><img src="https://zenodo.org/badge/592387295.svg" height="20" /></a>

---

### Codon Analyzer

Snakemake workflow for codon usage analysis, GC content calculation, and protein hydropathy profiling.

[GitHub](https://github.com/bibymaths/codonanalyzer)&nbsp;|&nbsp;[Docs](https://bibymaths.github.io/codonanalyzer/)
&nbsp;|&nbsp;<a href="https://doi.org/10.5281/zenodo.15384943"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.15384943.svg" height="20" /></a>

---

### CETSAx?NADPH

Snakemake-powered analysis pipeline for CETSA dose?response data, combining curve fitting, system-level analysis, and
sequence-based models to study protein stability responses to NADPH.

[GitHub](https://github.com/bibymaths/CETSAx)&nbsp;|&nbsp;
[Docs](https://bibymaths.github.io/CETSAx/)

---

## Algorithms & Infrastructure

### Sequence Aligner

Accelerated sequence alignment using SIMD and MPI for scalable, distributed analysis.

[GitHub](https://github.com/bibymaths/SequenceAligner)&nbsp;|&nbsp;[Docs](https://bibymaths.github.io/SequenceAligner/)
&nbsp;|&nbsp;<a href="https://doi.org/10.5281/zenodo.15414690"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.15384943.svg" height="20" /></a>

---

### pynetphorest

Modern Python re-implementation of NetPhorest for kinase?substrate scoring and phosphorylation crosstalk analysis.

[PyPI](https://pypi.org/project/pynetphorest/)&nbsp;|&nbsp;[GitHub](https://github.com/bibymaths/pynetphorest)
&nbsp;|&nbsp;<a href="https://doi.org/10.5281/zenodo.17784008"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.17784008.svg" height="20" /></a>

---

### bio-sea-pearl

Hybrid Python + Perl bioinformatics toolkit for sequence alignment, Markov modeling, sequence analysis, and
FM?index?based search, unified under a single Python CLI and API.

[GitHub](https://github.com/bibymaths/bio-sea-pearl)&nbsp;|&nbsp;
[Docs](https://bibymaths.github.io/bio-sea-pearl/)

---

### ode2sbml

Python package for converting Python-defined ODE systems into SBML Level 3 Version 2 models and PEtab bundles for
parameter estimation.

[PyPI](https://pypi.org/project/ode2sbml/)

---

### SequenceMSAligner

C++17 multiple sequence alignment tool for DNA and proteins using AVX2?vectorized Needleman?Wunsch with affine gaps,
OpenMP parallel refinement, and UPGMA guide trees.

[GitHub](https://github.com/bibymaths/SequenceMSAligner)&nbsp;|&nbsp;
[Docs](https://bibymaths.github.io/SequenceMSAligner/)

---

## Applied Bioinformatics & ML

### Liver Prediction

ML-based classification of liver cancer tissues with transcriptomic & epigenomic analysis.

[GitHub](https://github.com/bibymaths/liver_prediction)
&nbsp;|&nbsp;[Report](https://github.com/bibymaths/liver_prediction/blob/802744ab89e8aa0289a2f82b102f22f1c62edb70/report/DSLS_Project_Report_SS2022.pdf)
 
---  

### Prostate Cancer Biomarker Discovery

Identifying potent biomarkers for prostate cancer through pathway mining and gene-expression meta-analysis.

[GitHub](https://github.com/bibymaths/bachelor_thesis) | [![DOI](https://img.shields.io/badge/DOI-10.1515%2Fjib--2018--0080-blue)](https://doi.org/10.1515/jib-2018-0080)