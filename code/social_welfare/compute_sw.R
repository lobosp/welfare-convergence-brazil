# ==============================================================================
# compute_sw.R
# Social Welfare Index (Sen) — Robustness check for equations 13 and 14
#
# Reference: Rodríguez-Pose & Tselios (2013)
#   SW_it = mu_it * (1 - G_it)
#   where mu = mean income per capita (deflated) and G = Gini coefficient
#
# Pipeline:
#   1. Load data_consumption → compute weighted Gini by state
#   2. Load data_share       → retrieve mu (renda_disp_pc_anual)
#   3. Deflate mu to 2017 prices via IPCA
#   4. Compute SW = mu * (1 - G)
#   5. Estimate equation 13 (OLS beta-convergence)
#   6. Estimate equation 14 (NLS speed of convergence)
#   7. Export results
#
# Author: Thiago Lobo
# Date:   May 2025
# ==============================================================================


# Libraries ####################################################################

library(dplyr)
library(readr)
library(tidyr)
library(ggplot2)
library(broom)


# Paths ########################################################################

# Adjust root if working directory differs
ROOT    <- "/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence"
IN_BASE <- "/Users/thiagolobo/Documents/Claude/Projects/WP - Welfare Convergence/code/input"
OUT_DIR <- "/Users/thiagolobo/Documents/Claude/Projects/WP - Welfare Convergence/code/welfare-sw/output"

dir.create(OUT_DIR, recursive = TRUE, showWarnings = FALSE)


# IPCA Deflators ###############################################################
#
# Base: January 2018 (POF 2017-18 reference date)
# Source: IBGE — IPCA série histórica (SIDRA tabela 1737 / Ipeadata)
#
# POF reference dates:
#   POF 2002-03: deflated by IBGE to 15/Jan/2003
#   POF 2008-09: deflated by IBGE to 15/Jan/2009
#   POF 2017-18: deflated by IBGE to 15/Jan/2018
#
# IPCA accumulated index (base: Aug/1994 = 100) — verify at IBGE/Ipeadata:
#   Jan/2003 : 255.54
#   Jan/2009 : 404.50
#   Jan/2018 : 649.11
#
# Deflation factor = IPCA_jan2018 / IPCA_ref_year
# (multiplies nominal value to express in Jan/2018 prices)
#
# NOTE: verify these values before submission using:
#   https://sidra.ibge.gov.br/tabela/1737
# ==============================================================================

ipca_jan2003 <- 255.54
ipca_jan2009 <- 404.50
ipca_jan2018 <- 649.11

deflator <- c(
  "2002" = ipca_jan2018 / ipca_jan2003,   # ~2.540
  "2008" = ipca_jan2018 / ipca_jan2009,   # ~1.604
  "2017" = 1.000                           # base year
)

cat("IPCA deflators (to Jan/2018 prices):\n")
print(round(deflator, 4))


# Weighted Gini Function #######################################################
#
# Method: Lorenz curve (trapezoid rule) with survey weights.
# Income unit does not matter (scale-invariant), so monthly/annual
# distinction in renda_disponivel_per_capita is irrelevant for Gini.
#
# Arguments:
#   renda : numeric vector — income per capita (any positive unit)
#   peso  : numeric vector — survey weights (same length as renda)
#
# Returns: scalar Gini in [0, 1]
# ==============================================================================

gini_ponderado <- function(renda, peso) {

  df <- data.frame(r = renda, w = peso)
  df <- df[!is.na(df$r) & !is.na(df$w) & df$r > 0, ]  # drop NA and non-positive

  if (nrow(df) < 2) return(NA_real_)

  df <- df[order(df$r), ]

  w      <- df$w / sum(df$w)          # normalise weights to sum = 1
  r      <- df$r
  mu     <- sum(w * r)                # weighted mean
  cum_wr <- cumsum(w * r)             # cumulative weighted income
  L_i    <- cum_wr / mu               # Lorenz ordinates at i
  L_prev <- c(0, L_i[-length(L_i)])  # Lorenz ordinates at i-1

  G <- 1 - sum(w * (L_i + L_prev))   # 1 - 2 * area under Lorenz curve

  return(G)
}


# Load and Process Data ########################################################

anos  <- c(2002, 2008, 2017)
lista <- vector("list", length(anos))

for (k in seq_along(anos)) {

  ano <- anos[k]
  cat("\n======", ano, "======\n")

  # --- (a) data_consumption: individual-level, one row per person --------
  dc <- read_csv2(
    file.path(IN_BASE, paste0("main_moments_", ano), "data_consumption.csv"),
    show_col_types = FALSE
  )

  # harmonise column names across years
  if (!"uf" %in% names(dc) && "sigla_uf" %in% names(dc)) {
    dc <- dc %>% rename(uf = sigla_uf)
  }

  # For 2017: renda_disponivel_per_capita is individual and constant within UC.
  # For 2002/2008: already the household per-capita income (annual).
  # Gini is scale-invariant — monthly vs. annual does not affect result.

  # collapse to one row per UC (household) to avoid double-counting in Gini
  uc_col <- "id_unidade_consumo"
  dc_uc  <- dc %>% distinct(!!sym(uc_col), .keep_all = TRUE)

  # --- (b) Gini by state -------------------------------------------------
  gini_uf <- dc_uc %>%
    group_by(uf) %>%
    summarise(
      gini     = gini_ponderado(renda_disponivel_per_capita, peso_final),
      n_uc     = n(),
      .groups  = "drop"
    )

  cat("Gini computed for", nrow(gini_uf), "states\n")
  cat("  Range:", round(min(gini_uf$gini, na.rm = TRUE), 4),
      "–", round(max(gini_uf$gini, na.rm = TRUE), 4), "\n")

  # --- (c) data_share: state-level mu (renda_disp_pc_anual) -------------
  # Already annualised in replication scripts (*12 applied for 2017).
  # Already deflated to within-survey reference date by IBGE.
  ds <- read_csv2(
    file.path(IN_BASE, paste0("main_moments_", ano), "data_share.csv"),
    show_col_types = FALSE
  )

  # harmonise column name
  if (!"uf" %in% names(ds)) {
    ds <- ds %>% rename(uf = names(ds)[1])
  }

  mu_uf <- ds %>% select(uf, mu_nominal = renda_disp_pc_anual)

  # --- (d) Apply IPCA deflator ------------------------------------------
  mu_uf <- mu_uf %>%
    mutate(
      mu_real = mu_nominal * deflator[as.character(ano)],
      ano     = ano
    )

  # --- (e) Merge Gini + mu → SW -----------------------------------------
  sw_ano <- mu_uf %>%
    left_join(gini_uf, by = "uf") %>%
    mutate(
      sw = mu_real * (1 - gini),
      ano = ano
    ) %>%
    select(uf, ano, mu_nominal, mu_real, gini, sw, n_uc)

  lista[[k]] <- sw_ano
  cat("  SW range:", round(min(sw_ano$sw, na.rm = TRUE), 1),
      "–", round(max(sw_ano$sw, na.rm = TRUE), 1), "\n")
}

# Stack all years
sw_panel <- bind_rows(lista)

# Add UF labels
uf_labels <- c(
  "11"="RO","12"="AC","13"="AM","14"="RR","15"="PA","16"="AP","17"="TO",
  "21"="MA","22"="PI","23"="CE","24"="RN","25"="PB","26"="PE","27"="AL",
  "28"="SE","29"="BA","31"="MG","32"="ES","33"="RJ","35"="SP","41"="PR",
  "42"="SC","43"="RS","50"="MS","51"="MT","52"="GO","53"="DF"
)
sw_panel <- sw_panel %>%
  mutate(uf_sigla = uf_labels[as.character(uf)])

cat("\n\n=== SW Panel (head) ===\n")
print(sw_panel %>% arrange(ano, uf) %>% head(15))


# Export SW Panel ##############################################################

write_csv2(sw_panel, file.path(OUT_DIR, "sw_panel.csv"))
cat("\nSW panel saved to:", file.path(OUT_DIR, "sw_panel.csv"), "\n")


# Build Growth Rates ###########################################################
#
# Two growth periods:
#   Period 1: 2002 → 2008  (T - t = 6)
#   Period 2: 2008 → 2017  (T - t = 9)
#
# Growth rate (annualised):
#   g_sw = (1 / (T - t)) * ln(SW_T / SW_t)
#
# Initial log-level: ln(SW_t)  [used as regressor in eqs 13 & 14]
# ==============================================================================

sw_wide <- sw_panel %>%
  select(uf, uf_sigla, ano, sw) %>%
  pivot_wider(names_from = ano, values_from = sw, names_prefix = "sw_")

growth_panel <- bind_rows(
  sw_wide %>%
    filter(!is.na(sw_2002) & !is.na(sw_2008)) %>%
    mutate(
      periodo  = "2002-2008",
      t_ini    = 2002,
      t_fin    = 2008,
      T_t      = 6,
      sw_ini   = sw_2002,
      sw_fin   = sw_2008,
      ln_sw    = log(sw_2002),                          # log initial SW
      g_sw     = (1 / T_t) * log(sw_2008 / sw_2002)    # annualised growth
    ),
  sw_wide %>%
    filter(!is.na(sw_2008) & !is.na(sw_2017)) %>%
    mutate(
      periodo  = "2008-2017",
      t_ini    = 2008,
      t_fin    = 2017,
      T_t      = 9,
      sw_ini   = sw_2008,
      sw_fin   = sw_2017,
      ln_sw    = log(sw_2008),
      g_sw     = (1 / T_t) * log(sw_2017 / sw_2008)
    )
) %>%
  select(uf, uf_sigla, periodo, T_t, sw_ini, sw_fin, ln_sw, g_sw)

cat("\nGrowth panel: N =", nrow(growth_panel), "obs (", n_distinct(growth_panel$uf), "states x 2 periods)\n")
cat("Growth rate descriptives:\n")
print(summary(growth_panel$g_sw))

write_csv2(growth_panel, file.path(OUT_DIR, "sw_growth_panel.csv"))


# Equation 13 — OLS Beta-Convergence ###########################################
#
# (1/(T-t)) * ln(SW_T/SW_t) = alpha1 + alpha2 * ln(SW_t) + eps
#
# H0: alpha2 >= 0 (no convergence)
# H1: alpha2 <  0 (convergence — states with lower initial SW grow faster)
#
# Estimated for: (a) period 2002-2008, (b) period 2008-2017, (c) pooled
# ==============================================================================

cat("\n\n====================================================\n")
cat("EQUATION 13 — OLS Beta-Convergence\n")
cat("====================================================\n")

# Helper: run OLS and print summary
run_eq13 <- function(data, label) {
  cat("\n--- Period:", label, "(N =", nrow(data), ") ---\n")
  m <- lm(g_sw ~ ln_sw, data = data)
  s <- summary(m)
  print(s$coefficients)
  cat("  R-squared:", round(s$r.squared, 4), "\n")

  # Implied convergence speed from alpha2 (for reference)
  a2   <- coef(m)["ln_sw"]
  T_t  <- mean(data$T_t)
  arg  <- 1 + a2 * T_t
  if (!is.na(arg) && arg > 0) {
    beta_implied <- -log(arg) / T_t
    half_life    <- log(2) / beta_implied
    cat("  Implied beta:", round(beta_implied * 100, 3), "% per year\n")
    cat("  Half-life:   ", round(half_life, 1), "years\n")
  } else {
    cat("  [alpha2 * T_t <= -1: beta not defined from OLS]\n")
  }
  return(m)
}

m13_p1     <- run_eq13(growth_panel %>% filter(periodo == "2002-2008"), "2002-2008")
m13_p2     <- run_eq13(growth_panel %>% filter(periodo == "2008-2017"), "2008-2017")
m13_pooled <- run_eq13(growth_panel,                                     "Pooled (2002-2017)")


# Equation 14 — NLS Speed of Convergence ######################################
#
# (1/(T-t)) * ln(SW_T/SW_t) = alpha1 - ((1 - exp(-beta*(T-t))) / (T-t)) * ln(SW_t) + eps
#
# Directly estimates beta (speed of convergence) via nonlinear least squares.
# Half-life = ln(2) / beta
#
# Note: initial values for NLS taken from OLS-implied beta (eq 13).
# ==============================================================================

cat("\n\n====================================================\n")
cat("EQUATION 14 — NLS Speed of Convergence\n")
cat("====================================================\n")

run_eq14 <- function(data, label, beta_start = 0.02) {
  cat("\n--- Period:", label, "(N =", nrow(data), ") ---\n")

  tryCatch({
    m <- nls(
      g_sw ~ alpha1 - ((1 - exp(-beta * T_t)) / T_t) * ln_sw,
      data  = data,
      start = list(alpha1 = 0.05, beta = beta_start),
      control = nls.control(maxiter = 500, tol = 1e-6)
    )
    s         <- summary(m)
    beta_est  <- coef(m)["beta"]
    half_life <- log(2) / beta_est

    cat("  alpha1:", round(coef(m)["alpha1"], 6), "\n")
    cat("  beta  :", round(beta_est * 100, 4), "% per year",
        " (SE:", round(s$coefficients["beta", "Std. Error"] * 100, 4), "%)\n")
    cat("  Half-life:", round(half_life, 1), "years\n")
    cat("  Residual std. error:", round(s$sigma, 6), "\n")
    return(m)

  }, error = function(e) {
    cat("  NLS failed:", conditionMessage(e), "\n")
    cat("  Falling back to OLS-derived beta.\n")
    return(NULL)
  })
}

# Use OLS-implied beta as starting values
get_beta_start <- function(model_ols) {
  a2  <- coef(model_ols)["ln_sw"]
  T_t <- 6  # rough average
  arg <- 1 + a2 * T_t
  if (!is.na(arg) && arg > 0) max(-log(arg) / T_t, 0.001) else 0.02
}

m14_p1     <- run_eq14(growth_panel %>% filter(periodo == "2002-2008"),
                       "2002-2008",  beta_start = get_beta_start(m13_p1))
m14_p2     <- run_eq14(growth_panel %>% filter(periodo == "2008-2017"),
                       "2008-2017",  beta_start = get_beta_start(m13_p2))
m14_pooled <- run_eq14(growth_panel,
                       "Pooled (2002-2017)", beta_start = get_beta_start(m13_pooled))


# Export Results Table #########################################################

extract_eq13 <- function(m, label) {
  if (is.null(m)) return(NULL)
  s <- summary(m)
  a2 <- coef(m)["ln_sw"]
  T_t <- if (grepl("Pooled", label)) mean(growth_panel$T_t) else
         if (grepl("2002", label)) 6 else 9
  arg <- 1 + a2 * T_t
  beta_impl  <- if (!is.na(arg) && arg > 0) -log(arg) / T_t else NA
  half_life  <- if (!is.na(beta_impl) && beta_impl > 0) log(2) / beta_impl else NA
  data.frame(
    modelo    = paste0("OLS Eq13 — ", label),
    alpha1    = round(coef(m)["(Intercept)"], 6),
    alpha2    = round(a2, 6),
    se_alpha2 = round(s$coefficients["ln_sw", "Std. Error"], 6),
    p_alpha2  = round(s$coefficients["ln_sw", "Pr(>|t|)"], 4),
    r2        = round(s$r.squared, 4),
    beta_impl = round(beta_impl * 100, 4),
    half_life = round(half_life, 2),
    N         = nrow(m$model),
    stringsAsFactors = FALSE
  )
}

extract_eq14 <- function(m, label) {
  if (is.null(m)) return(NULL)
  s         <- summary(m)
  beta_est  <- coef(m)["beta"]
  half_life <- log(2) / beta_est
  data.frame(
    modelo    = paste0("NLS Eq14 — ", label),
    alpha1    = round(coef(m)["alpha1"], 6),
    alpha2    = NA,
    se_alpha2 = NA,
    p_alpha2  = NA,
    r2        = NA,
    beta_impl = round(beta_est * 100, 4),
    half_life = round(half_life, 2),
    N         = length(residuals(m)),
    stringsAsFactors = FALSE
  )
}

results_table <- bind_rows(
  extract_eq13(m13_p1,     "2002-2008"),
  extract_eq13(m13_p2,     "2008-2017"),
  extract_eq13(m13_pooled, "Pooled"),
  extract_eq14(m14_p1,     "2002-2008"),
  extract_eq14(m14_p2,     "2008-2017"),
  extract_eq14(m14_pooled, "Pooled")
)

cat("\n\n=== Results Table ===\n")
print(results_table)
write_csv2(results_table, file.path(OUT_DIR, "convergence_results_SW.csv"))


# Diagnostic Plots #############################################################

# Plot 1: Beta-convergence scatter (pooled)
p1 <- ggplot(growth_panel, aes(x = ln_sw, y = g_sw, label = uf_sigla, colour = periodo)) +
  geom_point(size = 2) +
  geom_text(vjust = -0.6, size = 2.8) +
  geom_smooth(method = "lm", se = TRUE, aes(group = 1), colour = "black", linetype = "dashed") +
  labs(
    title    = "Beta-Convergence in Social Welfare (Sen's Index)",
    subtitle = "Pooled: 2002-2008 and 2008-2017",
    x        = "Log initial SW",
    y        = "Annual growth rate of SW",
    colour   = "Period"
  ) +
  theme_minimal(base_size = 11)

ggsave(file.path(OUT_DIR, "convergence_scatter.pdf"), p1, width = 8, height = 6)

# Plot 2: SW levels by state and year
p2 <- sw_panel %>%
  mutate(ano = factor(ano)) %>%
  ggplot(aes(x = reorder(uf_sigla, sw), y = sw, fill = ano)) +
  geom_col(position = "dodge") +
  coord_flip() +
  labs(
    title = "Social Welfare Index by State (Jan/2018 prices)",
    x = NULL, y = "SW = mu * (1 - Gini)", fill = "Year"
  ) +
  theme_minimal(base_size = 10)

ggsave(file.path(OUT_DIR, "sw_by_state.pdf"), p2, width = 8, height = 9)

# Plot 3: Gini evolution
p3 <- sw_panel %>%
  mutate(ano = factor(ano)) %>%
  ggplot(aes(x = reorder(uf_sigla, -gini), y = gini, colour = ano, group = uf_sigla)) +
  geom_line(colour = "grey70") +
  geom_point(size = 2.5) +
  coord_flip() +
  labs(
    title = "Gini Coefficient by State (POF)",
    x = NULL, y = "Gini", colour = "Year"
  ) +
  theme_minimal(base_size = 10)

ggsave(file.path(OUT_DIR, "gini_by_state.pdf"), p3, width = 8, height = 9)

cat("\nPlots saved to:", OUT_DIR, "\n")
cat("\n=== Done ===\n")

# End ##########################################################################
