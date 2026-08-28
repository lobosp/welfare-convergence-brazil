# Welfare Convergence in the Brazilian States

Replication package and LaTeX source for *"Welfare convergence in the Brazilian States"* (Thiago Pereira Lobo), submitted to the *Journal of Macroeconomics*.

## Abstract

In this paper, we examine whether living standards converge across Brazilian states when well-being is measured beyond GDP per capita. Using the consumption-equivalent welfare metric of Jones & Klenow (2016), we construct state-level welfare indices for 2002, 2008, and 2017. The welfare measure aggregates consumption, leisure, life expectancy, and intertemporal inequality in consumption and leisure, and is computed relative to a benchmark state (São Paulo). Between 2002 and 2017, average welfare rose by 42.7%, compared with 24.2% for income per capita, implying that GDP growth substantially understates improvements in broader well-being. Both welfare and GDP per capita exhibit absolute β-convergence, but welfare converges markedly faster: the implied half-life is 27 years for welfare versus 51 years for GDP per capita. A component decomposition indicates that accelerated welfare convergence is driven primarily by declines in intertemporal consumption and leisure inequality and by increases in leisure.

## Repository structure

```
paper/                  LaTeX source of the paper
├── main.tex            Main document (compile this)
├── references.bib      Bibliography
├── figures/             Figures used in the paper
└── tables/               Regression / results tables (\input by main.tex)

code/                   Analysis scripts
├── main_moments/         Builds the state-level consumption, expense, leisure
│                         and share moments from the microdata (2002, 2008, 2017)
├── social_welfare/       Computes the Sen social-welfare index (robustness
│                         check against Rodríguez-Pose & Tselios 2013)
└── welfare_lambda_growth/ Computes the consumption-equivalent welfare index
                            (lambda), welfare growth/convergence statistics,
                            and the VSL/discount-factor/theta robustness table
                            requested by the referee
```

## Reproducing the paper

1. Compile `paper/main.tex` with a standard LaTeX toolchain (tested with `pdflatex` + `bibtex`, style `apalike`).
2. The scripts in `code/` expect the underlying PNAD/PNADC microdata (not included here — see Data below) and write their outputs (moments, tables, figures) back into the paths referenced by `paper/`.

## Data

The underlying household-survey microdata and the intermediate moment files generated from it are not included in this repository (they are large and mostly derived from restricted/bulk IBGE microdata). `code/main_moments/` documents how the state-level moments are built from that microdata; `code/welfare_lambda_growth/` and `code/social_welfare/` consume those moments to produce the welfare indices and tables used in `paper/`.

## Notes

- This repository contains only the final versions of the code and paper. Earlier drafts, robustness iterations, and intermediate output files from the research process are kept in the author's local working folder and are not part of this repository.
- Author: Thiago Pereira Lobo (thiagoplobo@gmail.com)
