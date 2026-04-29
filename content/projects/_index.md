---
title: ""
date: 2026-04-29
---

<style>
  .docker-note {
    border-left: 4px solid var(--primary);
    background: var(--theme);        /* matches page background exactly */
    border: 1px solid var(--border); /* subtle outline to define the box */
    border-left: 4px solid var(--primary); /* override left border to keep accent */
    border-radius: 0 8px 8px 0;
    padding: 14px 18px;
    margin: 20px 0;
    display: flex;
    align-items: flex-start;
    gap: 12px;
    font-family: sans-serif;
  }
  .docker-note svg.icon { flex-shrink: 0; margin-top: 2px; fill: var(--primary); }
  .docker-note .title  { color: var(--primary); font-size: 15px; font-weight: bold; }
  .docker-note p       { margin: 6px 0 0; color: var(--content); font-size: 14px; line-height: 1.6; }
  .docker-note .btn    {
    display: inline-flex; align-items: center; gap: 6px;
    margin-top: 10px; padding: 5px 12px;
    background: var(--primary); color: var(--theme);
    border-radius: 6px; text-decoration: none;
    font-size: 13px; font-weight: 600;
  }
  .docker-note .btn:hover { opacity: 0.85; }
</style>

<div class="docker-note">
  <svg class="icon" width="28" height="28" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
    <path d="M13.983 11.078h2.119a.186.186 0 0 0 .186-.185V9.006a.186.186 0 0 0-.186-.186h-2.119a.185.185 0 0 0-.185.185v1.888c0 .102.083.185.185.185m-2.954-5.43h2.118a.186.186 0 0 0 .186-.186V3.574a.186.186 0 0 0-.186-.185h-2.118a.185.185 0 0 0-.185.185v1.888c0 .102.082.185.185.185m0 2.716h2.118a.187.187 0 0 0 .186-.186V6.29a.186.186 0 0 0-.186-.185h-2.118a.185.185 0 0 0-.185.185v1.887c0 .102.082.185.185.186m-2.93 0h2.12a.186.186 0 0 0 .184-.186V6.29a.185.185 0 0 0-.185-.185H8.1a.185.185 0 0 0-.185.185v1.887c0 .102.083.185.185.186m-2.964 0h2.119a.186.186 0 0 0 .185-.186V6.29a.185.185 0 0 0-.185-.185H5.136a.186.186 0 0 0-.186.185v1.887c0 .102.084.185.186.186m5.893 2.715h2.118a.186.186 0 0 0 .186-.185V9.006a.186.186 0 0 0-.186-.186h-2.118a.185.185 0 0 0-.185.185v1.888c0 .102.082.185.185.185m-2.93 0h2.12a.185.185 0 0 0 .184-.185V9.006a.185.185 0 0 0-.184-.186h-2.12a.185.185 0 0 0-.185.185v1.888c0 .102.083.185.185.185m-2.964 0h2.119a.185.185 0 0 0 .185-.185V9.006a.185.185 0 0 0-.184-.186h-2.12a.186.186 0 0 0-.186.186v1.887c0 .102.084.185.186.185m-2.92 0h2.12a.186.186 0 0 0 .184-.185V9.006a.185.185 0 0 0-.184-.186h-2.12a.185.185 0 0 0-.185.185v1.888c0 .102.083.185.185.185M23.763 9.89c-.065-.051-.672-.51-1.954-.51-.338.001-.676.03-1.01.087-.248-1.7-1.653-2.53-1.716-2.566l-.344-.199-.226.327c-.284.438-.49.922-.612 1.43-.23.97-.09 1.882.403 2.661-.595.332-1.55.413-1.744.42H.751a.751.751 0 0 0-.75.748 11.376 11.376 0 0 0 .692 4.062c.545 1.428 1.355 2.48 2.41 3.124 1.18.723 3.1 1.137 5.275 1.137.983.003 1.963-.086 2.93-.266a12.248 12.248 0 0 0 3.823-1.389c.98-.567 1.86-1.288 2.61-2.136 1.252-1.418 1.998-2.997 2.553-4.4h.221c1.372 0 2.215-.549 2.68-1.009.309-.293.55-.65.707-1.046l.098-.288Z"/>
  </svg>
    
<div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
  <span class="title">Docker Images available
    <a href="https://github.com/bibymaths?tab=packages" target="_blank" rel="noopener noreferrer">here</a>
  </span>
</div>
</div>

## Modelling & Simulation

### PhosKinTime

Python package for analyzing proteomics data, including time-course modelling and visualization.

{{< github url="https://github.com/bibymaths/phoskintime" >}}
{{< docs url="https://bibymaths.github.io/phoskintime/" >}}
{{< pypi pkg="phoskintime" >}}
{{< zenodo doi="10.5281/zenodo.15351017" record="15351017" >}}

---

### PhosCrosstalk

Systems-level phospho-network ODE modelling framework integrating PTM crosstalk, kinase-substrate networks, and
phosphosite time-series with multi-objective evolutionary optimisation.

{{< github url="https://github.com/bibymaths/phoscrosstalk" >}}

---

### Pharmacokinetic Modeling

Built an SBML-based ODE model of Tirzepatide to study how the drug is absorbed, distributed, and processed in the body.

{{< github url="https://github.com/bibymaths/tirzepatide-model" >}}
{{< zenodo doi="10.5281/zenodo.14976788" record="14976788" >}}

---

### Hsp90 smFRET Analysis Pipeline

Single-molecule FRET kinetic modelling with multistart optimisation, bootstrapping, and sensitivity analysis.

{{< github url="https://github.com/bibymaths/hsp90-smFRET-model" >}}
{{< docs url="https://bibymaths.github.io/hsp90-smfret-model/" >}}
{{< zenodo doi="10.5281/zenodo.19708499" record="19708499" >}}

---

### PhosphoVelocity

Bayesian phosphosite velocity modelling pipeline for LC-MS/MS time-course phosphoproteomics, reconstructing latent
trajectories and phosphorylation velocity to infer kinase activity dynamics.

{{< docs url="https://bibymaths.github.io/phospho-velocity/" >}}

---

### Allen Cahn tumour growth model

High-performance JAX-based simulator for the non-isothermal Allen Cahn tumour growth model, coupling tumour cells,
temperature, and nutrient dynamics with spectral or finite difference solvers.

{{< github url="https://github.com/bibymaths/acthermal_tumor" >}}
{{< pypi pkg="acthermal-tumor" >}}


---

### Cancer robustness-load trade-off (RLTO) model 

A practical Python framework inspired by the robustness-load trade-off (RLTO) model described in Choi et al. (Science Advances, 2026), but reframed for cancer systems biology.

{{< github url="https://github.com/bibymaths/cancer-rlto" >}}
{{< docs url="https://bibymaths.github.io/cancer-rlto/" >}}
{{< zenodo doi="10.5281/zenodo.19516930" record="19516930" >}}

--- 

### CNA-ResistDynamics

Dynamical modelling of chemotherapy resistance from liquidCNA measurements.

{{< github url="https://github.com/bibymaths/cna-resistdynamics" >}}
{{< docs url="https://bibymaths.github.io/cna-resistdynamics/" >}}
{{< zenodo doi="10.5281/zenodo.19645484" record="19645484" >}}

--- 

## Pipelines & Workflows

### SARS-CoV-2 lineage reconstruction

Nextflow-powered pipeline for SARS-CoV-2 genome reconstruction.

{{< github url="https://github.com/bibymaths/nf-illumina2lineage" >}}
{{< docs url="https://bibymaths.github.io/nf-illumina2lineage/" >}}
{{< zenodo doi="10.5281/zenodo.17956460" record="17956460" >}}

---

### Genome Read Mapping and Annotation

Nextflow workflow for matching sequencing reads to a reference genome and annotating those matches with gene, TSS, CpG, and repeat metadata.

{{< github url="https://github.com/bibymaths/nf-grmap" >}}
{{< docs url="https://bibymaths.github.io/nf-grmap/" >}}
{{< zenodo doi="10.5281/zenodo.15390190" record="15390190" >}}

---

### Codon Analyzer

Nextflow DSL2 pipeline for DNA multi-FASTA analysis with per-record fanout into Perl processing modules.

{{< github url="https://github.com/bibymaths/codonanalyzer" >}}
{{< docs url="https://bibymaths.github.io/codonanalyzer/" >}}
{{< zenodo doi="10.5281/zenodo.15384943" record="15384943" >}}

---

### CETSAxNADPH

CETSA-MS modelling toolkit for dose–response analysis, binder classification, Bayesian inference, ML curve typing, and proteome-wide stability networks.

{{< github url="https://github.com/bibymaths/CETSAx" >}}
{{< docs url="https://bibymaths.github.io/CETSAx/" >}}
{{< zenodo doi="10.5281/zenodo.19634908" record="19634908" >}}

---

## Algorithms & Infrastructure

### Sequence Aligner

A high-performance tool for global and local sequence alignment using Needleman-Wunsch, Smith-Waterman, and LCS algorithms, accelerated with MPI, OpenMP, and SIMD for DNA and protein sequences.

{{< github url="https://github.com/bibymaths/SequenceAligner" >}}
{{< docs url="https://bibymaths.github.io/SequenceAligner/" >}}
{{< zenodo doi="10.5281/zenodo.15414690" record="15414690" >}}

---

### SequenceMSAligner

A high-performance tool for Multiple Sequence Alignment using AVX2 + affine gap combination.

{{< github url="https://github.com/bibymaths/SequenceMSAligner" >}}
{{< docs url="https://bibymaths.github.io/SequenceMSAligner/" >}}

---

### PyNetPhorest

Modern Python re-implementation of NetPhorest for kinase-substrate scoring and phosphorylation crosstalk analysis.

{{< github url="https://github.com/bibymaths/pynetphorest" >}}
{{< pypi pkg="pynetphorest" >}}
{{< zenodo doi="10.5281/zenodo.17784008" record="17784008" >}}

---

### PyNetworKIN

A modernised Python 3 port of the original NetworKIN 3.0 tool (Linding, Jensen, Horn & Kim, 2005–2013), extended to support STRING v12 protein interaction data

{{< github url="https://github.com/bibymaths/pynetworkin" >}}
{{< docs url="https://bibymaths.github.io/pynetworkin/" >}}
{{< pypi pkg="pynetworkin-bio" >}}

---

### bio-sea-pearl

Hybrid Python + Perl bioinformatics toolkit for sequence alignment, Markov modeling, sequence analysis, and
FM-index-based search, unified under a single Python CLI and API.

{{< github url="https://github.com/bibymaths/bio-sea-pearl" >}}
{{< docs url="https://bibymaths.github.io/bio-sea-pearl/" >}}
{{< zenodo doi="10.5281/zenodo.19435099" record="19435099" >}}

---

### ode2sbml

Python package for converting Python-defined ODE systems into SBML Level 3 Version 2 models and PEtab bundles for
parameter estimation.

{{< pypi pkg="ode2sbml" >}}

---

## Visualization 

### Fast DP Plotter

Rust-accelerated dot plot renderer for bioinformatics data, available as a Python library, CLI, and desktop GUI.

{{< github url="https://github.com/bibymaths/fast-dp-plotter" >}}
{{< docs url="https://bibymaths.github.io/fast-dp-plotter/" >}}

---

## Applied Bioinformatics & ML

### Liver Prediction

ML-based classification of liver cancer tissues with transcriptomic & epigenomic analysis.

{{< github url="https://github.com/bibymaths/liver_prediction" >}}
{{< report url="https://github.com/bibymaths/liver_prediction/blob/802744ab89e8aa0289a2f82b102f22f1c62edb70/report/DSLS_Project_Report_SS2022.pdf" >}}

---  

### Prostate Cancer Biomarker Discovery

Identifying potent biomarkers for prostate cancer through pathway mining and gene-expression meta-analysis.

{{< github url="https://github.com/bibymaths/bachelor_thesis" >}} 
[![DOI](https://img.shields.io/badge/DOI-10.1515%2Fjib--2018--0080-blue)](https://doi.org/10.1515/jib-2018-0080)