#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
robustness_vsl_v9.py
====================
Robustness table: sensibilidade das conclusoes principais ao VSL,
fator de desconto (B) e disutilidade do trabalho (theta).

Atende ao pedido do referee (Ponto 1, segunda rodada):
  "report the key headline outcomes under the main alternative VSL scenarios
   already explored (and, if feasible, alongside the discount-factor
   alternatives). A compact table... welfare growth rates and convergence
   coefficients/half-lives by VSL assumption."

Metricas reportadas por cenario e por periodo:
  (i)  Wedge cross-seccional medio: mean_i[ log(lambda_i) - log(y_tilde_i) ]
  (ii) Taxa de crescimento do bem-estar vs PIB per capita
  (iii) beta-convergencia OLS  -> coeficiente, SE, R2, beta implicito, meia-vida
  (iv) beta-convergencia NLS (Barro 1992) -> beta direto, SE, meia-vida

Cenarios:
  VSL (B = 0.99, theta baseline fixos):
    - Baseline        : ValueofLife = 1.31 x 1.77 = 2.32 mi BRL
    - VSL_EE          : ValueofLife = 2.44 mi BRL   [Pereira et al. 2020]
    - VSL_IPEA        : ValueofLife = 5.50 mi BRL   [Stivali 2023, mediana]
    - VSL_Ceiling     : ValueofLife = 17.20 mi BRL  [Stivali 2023, upper-bound]
  Fator de desconto (VSL e theta baseline fixos):
    - B = 0.96        : [Ellery Junior e Bugarin, 2003]
    - B = 0.90        : [Issler e Piqueira, 2001]
  Disutilidade do trabalho (VSL e B baseline fixos):
    - theta_2008      : theta = 6.21  [recalibrado com horas PNAD 2008]
    - theta_2017      : theta = 11.5  [recalibrado com horas PNAD 2017]

Total: 8 cenarios x 3 periodos = 24 linhas na tabela de robustez.

Adicionalmente: Analise de nivel de bem-estar
  Lambda de SP 2008 = 100, usando theta calibrado para 2008 (theta = 6.21)
  Lambda de SP 2017 = 100, usando theta calibrado para 2017 (theta = 11.5)
  Referencia: SP do proprio ano (sem fixacao em SP 2002).
  Output separado: welfare_levels_v9.xlsx

v4: adicionado periodo 2002-2017 (T=15).
v5: adicionado mean_log_lambda_ini e mean_log_lambda_fin.
v6: adicionado cenarios theta_2008 e theta_2017; referencia fixada em SP 2002
    para todos os anos (via monkey-patch de set_data_of_reference).
v7: adicionada analise de nivel (lambda SP do ano = 100) para 2008 e 2017,
    com thetas calibrados por ano; novo output welfare_levels_v7.xlsx.
v9: adicionado ano 2002 na analise de nivel (welfare_levels_v9.xlsx);
    theta de 2002 = 6.219061 (baseline); aba de comparacao cruzada
    expandida para os tres anos (2002, 2008, 2017).
v8: CORRECAO DE BUG — theta nao afetava log_lambda na v7.
    Causa raiz: log_lambda depende de Evofl (lido direto de mainmoments_dic
    com vofla pre-computado) e de vofl_bar/vofl_barZ (calculados em runtime
    com theta). Algebricamente terml + terml_ineq = Evofl - EvoflZ, o que
    cancela o theta de runtime. Para variar theta de forma efetiva e necessario
    recomputar vofla = -(theta/ee)*(1-la)^ee no proprio mainmoments_dic usando
    os valores brutos de la (lazer por idade).
    Solucao: monkey-patch em set_main_moment_dic_from_folder que recomputa
    vofla para todos os estados e idades usando o theta do cenario. Tambem
    limpa o cache _SP2002_REF ao inicio de cada cenario para que a referencia
    de SP 2002 seja recomputada com o vofla correto para aquele theta.

Dependencias:
  - WelfareLevel_v2.py na mesma pasta (NAO precisa de modificacao)
  - scipy   -> pip install scipy --break-system-packages
  - openpyxl -> pip install openpyxl --break-system-packages
"""

# ==============================================================================
# 0. CONFIGURACAO
# ==============================================================================

import os

try:
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    _candidates = [
        os.getcwd(),
        os.path.expanduser(
            "~/Documents/Claude/Projects/WP - Welfare Convergence/"
            "code/welfare-lambda-n-growth"
        ),
    ]
    SCRIPT_DIR = next(
        (p for p in _candidates if os.path.isfile(os.path.join(p, "WelfareLevel_v2.py"))),
        os.getcwd(),
    )

print(f"SCRIPT_DIR: {SCRIPT_DIR}")
print(f"WelfareLevel_v2.py encontrado: {os.path.isfile(os.path.join(SCRIPT_DIR, 'WelfareLevel_v2.py'))}")

OUTPUT_DIR = os.path.join(SCRIPT_DIR, "output", "robustness_vsl")

# ──────────────────────────────────────────────────────────────────────────────
# Cenarios combinados: VSL x B
#   Cada entrada: label, vsl (mi BRL), b (fator de desconto), tipo
#
#   VSL baseline = 1.31 x 1.77 = 2.3187 mi BRL  (igual ao codigo original)
#   Os valores VSL alternativos estao em milhoes de BRL (plug-in direto)
#   Fontes VSL: Stivali (2023) IPEA; Pereira et al. (2020) EE
#   Fontes B  : Ellery Junior e Bugarin (2003); Issler e Piqueira (2001)
# ──────────────────────────────────────────────────────────────────────────────
_VSL_BASE   = 1.31 * 1.77   # = 2.3187 mi BRL
_B_BASE     = 0.99
_THETA_BASE = 6.219061      # valor para 2002 (replicacao_2002_main_moments)

SCENARIOS = [
    # --- variacao de VSL (B e theta baseline fixos) ---
    {
        "label": "Baseline",
        "type":  "VSL",
        "vsl":   _VSL_BASE,
        "B":     _B_BASE,
        "theta": None,
        "note":  "VSL = 1.31x1.77 mi BRL; B = 0.99; theta = baseline",
    },
    {
        "label": "VSL_EE (Pereira et al. 2020)",
        "type":  "VSL",
        "vsl":   2.44,
        "B":     _B_BASE,
        "theta": None,
        "note":  "VSL = 2.44 mi BRL; B = 0.99; theta = baseline",
    },
    {
        "label": "VSL_IPEA (Stivali 2023, median)",
        "type":  "VSL",
        "vsl":   5.50,
        "B":     _B_BASE,
        "theta": None,
        "note":  "VSL = 5.50 mi BRL; B = 0.99; theta = baseline",
    },
    {
        "label": "VSL_Ceiling (Stivali 2023, UB)",
        "type":  "VSL",
        "vsl":   17.20,
        "B":     _B_BASE,
        "theta": None,
        "note":  "VSL = 17.20 mi BRL; B = 0.99; theta = baseline",
    },
    # --- variacao de B (VSL e theta baseline fixos) ---
    {
        "label": "B = 0.96 (Ellery Jr. & Bugarin 2003)",
        "type":  "B",
        "vsl":   _VSL_BASE,
        "B":     0.96,
        "theta": None,
        "note":  "VSL = baseline; B = 0.96; theta = baseline",
    },
    {
        "label": "B = 0.90 (Issler & Piqueira 2001)",
        "type":  "B",
        "vsl":   _VSL_BASE,
        "B":     0.90,
        "theta": None,
        "note":  "VSL = baseline; B = 0.90; theta = baseline",
    },
    # --- variacao de theta (VSL e B baseline fixos) ---
    {
        "label": "theta_2008 (PNAD 2008)",
        "type":  "theta",
        "vsl":   _VSL_BASE,
        "B":     _B_BASE,
        "theta": 6.21,
        "note":  "VSL = baseline; B = 0.99; theta = 6.21 (recalibrado 2008)",
    },
    {
        "label": "theta_2017 (PNAD 2017)",
        "type":  "theta",
        "vsl":   _VSL_BASE,
        "B":     _B_BASE,
        "theta": 11.5,
        "note":  "VSL = baseline; B = 0.99; theta = 11.5 (recalibrado 2017)",
    },
]

PERIODS = [
    {"label": "2002-2008", "t_ini": 2002, "t_fin": 2008, "T_t": 6},
    {"label": "2008-2017", "t_ini": 2008, "t_fin": 2017, "T_t": 9},
    {"label": "2002-2017", "t_ini": 2002, "t_fin": 2017, "T_t": 15},
]

# ──────────────────────────────────────────────────────────────────────────────
# Configuracao da analise de nivel de bem-estar
#   Para cada ano em LEVEL_YEARS, roda o modelo com theta calibrado para
#   aquele ano e usa SP do proprio ano como referencia (lambda_SP = 100).
# ──────────────────────────────────────────────────────────────────────────────
LEVEL_YEARS  = [2002, 2008, 2017]
LEVEL_THETAS = {
    2002: _THETA_BASE,  # baseline (replicacao_2002_main_moments)
    2008: 6.21,         # recalibrado com horas PNAD 2008
    2017: 11.5,         # recalibrado com horas PNAD 2017
}

# Configuracoes fixas — iguais ao baseline do paper
SHARE_TYPE   = "consump_share_full_income"
KIDS_LEISURE = 1
HH_SCALE     = 1
SILENT_MODE  = "on"
REF_UF_CODE  = 35   # IBGE code for Sao Paulo

# ==============================================================================
# 1. CARREGAR FUNCOES DO WelfareLevel_v2.py SEM EXECUTAR O CODIGO PRINCIPAL
# ==============================================================================

import types
import numpy as np

wl_path = os.path.join(SCRIPT_DIR, "WelfareLevel_v2.py")

with open(wl_path, "r", encoding="utf-8") as fh:
    source_lines = fh.readlines()

cutoff = None
for idx, line in enumerate(source_lines):
    if "# Main Code" in line and idx > 100:
        cutoff = idx
        break

if cutoff is None:
    raise RuntimeError(
        "Secao '# Main Code' nao encontrada em WelfareLevel_v2.py.\n"
        f"Arquivo: {wl_path}"
    )

wl = types.ModuleType("WelfareLevel_v2")
wl.__file__ = wl_path
exec(compile("".join(source_lines[:cutoff]), wl_path, "exec"), wl.__dict__)
print(f"OK: funcoes carregadas de WelfareLevel_v2.py (linhas 1-{cutoff})")

# ==============================================================================
# 2. IMPORTACOES ADICIONAIS
# ==============================================================================

import pandas as pd
import math
import warnings

try:
    from scipy.optimize import curve_fit
    SCIPY_OK = True
except ImportError:
    SCIPY_OK = False
    print("scipy nao encontrado — NLS sera calculado via Gauss-Newton interno.")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ------------------------------------------------------------------------------
# Funcoes estatisticas sem dependencia de scipy
# ------------------------------------------------------------------------------

def _t_pvalue(t_stat, df):
    """P-valor bilateral via aproximacao normal (erro < 1% para df >= 20)."""
    x    = abs(float(t_stat))
    pval = 2.0 * (1.0 - 0.5 * (1.0 + math.erf(x / math.sqrt(2.0))))
    return pval


def _gauss_newton_nls(y, x, T_t, alpha0=0.05, beta0=0.02,
                      max_iter=500, tol=1e-9):
    """
    NLS via Gauss-Newton para o modelo de Barro (1992):
      g_i = alpha - [(1 - exp(-beta*T)) / T] * x_i + eps

    Derivadas:
      dg/d_alpha = 1
      dg/d_beta  = -exp(-beta*T) * x_i
    """
    alpha = float(alpha0)
    beta  = max(float(beta0), 1e-6)
    y_vec = np.asarray(y, dtype=float)
    x_vec = np.asarray(x, dtype=float)
    n     = len(y_vec)

    for _ in range(max_iter):
        f_b   = (1.0 - np.exp(-beta * T_t)) / T_t
        y_hat = alpha - f_b * x_vec
        resid = y_vec - y_hat
        J = np.column_stack([
            np.ones(n),
            -np.exp(-beta * T_t) * x_vec,
        ])
        JtJ = J.T @ J
        try:
            delta = np.linalg.solve(JtJ, J.T @ resid)
        except np.linalg.LinAlgError:
            return float("nan"), float("nan"), float("nan")
        alpha += delta[0]
        beta  += delta[1]
        beta   = max(beta, 1e-6)
        if np.linalg.norm(delta) < tol:
            break

    f_b   = (1.0 - np.exp(-beta * T_t)) / T_t
    y_hat = alpha - f_b * x_vec
    resid = y_vec - y_hat
    s2    = (resid @ resid) / max(n - 2, 1)
    J     = np.column_stack([np.ones(n), -np.exp(-beta * T_t) * x_vec])
    try:
        cov  = s2 * np.linalg.inv(J.T @ J)
        se_b = math.sqrt(max(cov[1, 1], 0.0))
    except np.linalg.LinAlgError:
        se_b = float("nan")

    return alpha, beta, se_b


# ==============================================================================
# 3. PATCH DE PARAMETROS
# ==============================================================================
#
# 3a. Patch em define_parameters: injeta VSL, B e theta no retorno.
#
#    Retorno de define_parameters (indices):
#      0: a_grid
#      1: beta  (fator de desconto)
#      2: betaToTheA  (vetor beta^a, a = 0..99)
#      3: epsilon
#      4: ee
#      5: g
#      6: MaxAge
#      7: StartAge
#      8: theta
#      9: ValueofLife  (DataFrame com coluna "ValueofLife")
#
# 3b. Patch em set_main_moment_dic_from_folder: recomputa vofla no
#    mainmoments_dic usando o theta do cenario.
#
#    MOTIVACAO (v8 — correcao do bug de theta invariante):
#    Em WelfareLevel_v2.py, log_lambda e decomposto em cinco termos
#    (eq. 19). Os termos de lazer sao:
#      terml[i]      = vofl_bar[i] - vofl_barZ
#      terml_ineq[i] = (Evofl[i] - vofl_bar[i]) - (EvoflZ - vofl_barZ)
#    Somando:
#      terml[i] + terml_ineq[i] = Evofl[i] - EvoflZ
#    O theta de runtime aparece em vofl_bar e vofl_barZ mas CANCELA
#    algebricamente nessa soma. O que permanece — Evofl — e calculado
#    a partir de data_vofla lido diretamente de mainmoments_dic, cujos
#    valores foram pre-computados com o theta original dos arquivos de dados.
#    Portanto, variar theta via define_parameters nao tem efeito sobre
#    log_lambda.
#
#    A correcao consiste em recomputar vofla no proprio mainmoments_dic
#    usando os valores brutos de la (lazer por idade) e o novo theta:
#      vofla[a] = -(theta_new / ee) * (1 - la[a])^ee
#    onde ee = (1+epsilon)/epsilon = 2.0 (epsilon=1.0, fixo em define_parameters).
#    Isso afeta tanto u_bar (via compute_ubar -> util_a) quanto os termos
#    de lazer no calculo de log_lambda.
#
#    Obs.: para cenarios sem variacao de theta (theta=None), o mainmoments_dic
#    e carregado sem modificacao, preservando o comportamento original.
# ==============================================================================

_orig_define_parameters         = wl.define_parameters
_orig_set_data_of_reference     = wl.set_data_of_reference
_orig_set_main_moment_dic       = wl.set_main_moment_dic_from_folder

# Cache para dados de referencia de SP 2002 (resetado a cada cenario)
_SP2002_REF = {}

# Epsilon fixo em define_parameters (epsilon=1.0 => ee=2.0)
_EE_FIXED = 2.0


def _patch_params(vsl_value, b_value, theta_value=None):
    """
    Retorna versao de define_parameters com:
      ValueofLife = vsl_value   (indice 9)
      beta        = b_value     (indice 1)
      betaToTheA  = b_value^a   (indice 2)
      theta       = theta_value (indice 8) — somente se theta_value nao for None
    """
    def _patched(uf, JKParameters):
        result = list(_orig_define_parameters(uf, JKParameters))

        # Patch VSL
        vol = result[9].copy()
        vol["ValueofLife"] = float(vsl_value)
        result[9] = vol

        # Patch fator de desconto
        b = float(b_value)
        result[1] = b
        a_grid = result[0]
        betaToTheA = np.zeros(len(a_grid))
        for a in range(len(a_grid)):
            betaToTheA[a] = b ** a
        result[2] = betaToTheA

        # Patch theta (se fornecido)
        if theta_value is not None:
            result[8] = float(theta_value)

        return tuple(result)
    return _patched


def _patch_mainmoments_theta(theta_value=None):
    """
    Retorna versao de set_main_moment_dic_from_folder que, se theta_value
    nao for None, recomputa vofla para todos os estados e idades usando:
      vofla[a] = -(theta_value / ee) * (1 - la[a])^ee
    onde ee = 2.0 (epsilon=1.0 fixo).

    Isso garante que tanto u_bar (via compute_ubar) quanto os termos de
    lazer em log_lambda reflitam efetivamente o theta do cenario.

    Se theta_value for None, retorna o loader original sem modificacao.
    """
    if theta_value is None:
        return _orig_set_main_moment_dic

    def _patched_loader(year):
        mainmoments = _orig_set_main_moment_dic(year)
        theta = float(theta_value)
        ee    = _EE_FIXED
        for state_code in mainmoments:
            la = np.asarray(mainmoments[state_code]["la"], dtype=float)
            mainmoments[state_code]["vofla"] = -(theta / ee) * (1.0 - la) ** ee
        return mainmoments

    return _patched_loader


# ==============================================================================
# 4. RODAR MODELO PARA UM ANO E UM CENARIO
# ==============================================================================

def run_level(year, vsl_value, b_value, theta_value=None):
    """
    Executa wl.lambdastats_level com VSL, B e theta injetados.
    A referencia e sempre SP 2002 (via monkey-patch de set_data_of_reference).
    Retorna: results (DataFrame), log_lambda (DataFrame), y (DataFrame)

    v8: tambem patcha set_main_moment_dic_from_folder para recomputar vofla
    com o theta do cenario, corrigindo a invariancia de log_lambda a theta.
    """
    wl.define_parameters              = _patch_params(vsl_value, b_value, theta_value)
    wl.set_main_moment_dic_from_folder = _patch_mainmoments_theta(theta_value)  # v8

    # Hook de referencia SP2002:
    #   - Na primeira chamada de cada cenario (year=2002, _SP2002_REF vazio):
    #     captura os dados de referencia de SP2002 com os parametros atuais
    #     (incluindo vofla recomputado com theta do cenario) e os armazena.
    #   - Em chamadas seguintes (years 2008 e 2017): retorna sempre os dados
    #     de SP2002 do cenario corrente, garantindo comparabilidade intra-cenario.
    #   O cache e limpo ao inicio de cada cenario em build_panel (v8).
    def _sp2002_ref_hook(mainmoments_dic, StateMain, y, c_barRefYear):
        if "data" not in _SP2002_REF:
            result = _orig_set_data_of_reference(mainmoments_dic, StateMain, y, c_barRefYear)
            _SP2002_REF["data"] = result
            return result
        return _SP2002_REF["data"]

    wl.set_data_of_reference = _sp2002_ref_hook

    state_main = ["Sao Paulo", "SP", 35, year, 1]

    results, _keyfacts, log_lambda, y = wl.lambdastats_level(
        silent_mode         = SILENT_MODE,
        year                = year,
        StateMain           = state_main,
        KidsGetAdultLeisure = KIDS_LEISURE,
        HHSizeEquivScale    = HH_SCALE,
        share_type          = SHARE_TYPE,
        JKParameters        = "Brasil",
    )

    wl.define_parameters               = _orig_define_parameters
    wl.set_main_moment_dic_from_folder = _orig_set_main_moment_dic  # v8: restaura
    return results, log_lambda, y


def run_level_natural_ref(year, vsl_value, b_value, theta_value=None):
    """
    Executa wl.lambdastats_level com VSL, B e theta injetados.
    A referencia e SP do proprio ano (sem fixacao em SP 2002).
    Diferente de run_level: restaura _orig_set_data_of_reference para
    que o modelo use os dados de SP do ano corrente como benchmark.
    Retorna: results (DataFrame), log_lambda (DataFrame), y (DataFrame)

    v8: tambem patcha set_main_moment_dic_from_folder para recomputar vofla.
    """
    wl.define_parameters               = _patch_params(vsl_value, b_value, theta_value)
    wl.set_main_moment_dic_from_folder = _patch_mainmoments_theta(theta_value)  # v8
    wl.set_data_of_reference           = _orig_set_data_of_reference  # referencia natural

    state_main = ["Sao Paulo", "SP", 35, year, 1]

    results, _keyfacts, log_lambda, y = wl.lambdastats_level(
        silent_mode         = SILENT_MODE,
        year                = year,
        StateMain           = state_main,
        KidsGetAdultLeisure = KIDS_LEISURE,
        HHSizeEquivScale    = HH_SCALE,
        share_type          = SHARE_TYPE,
        JKParameters        = "Brasil",
    )

    wl.define_parameters               = _orig_define_parameters
    wl.set_main_moment_dic_from_folder = _orig_set_main_moment_dic  # v8: restaura
    wl.set_data_of_reference           = _orig_set_data_of_reference
    return results, log_lambda, y


# ==============================================================================
# 5. CONSTRUIR PAINEL PARA UM CENARIO (analise de crescimento — referencia SP 2002)
# ==============================================================================

def build_panel(vsl_value, b_value, theta_value=None, years=(2002, 2008, 2017)):
    """
    Roda o modelo para todos os anos e retorna painel com:
      cod_uf, uf_sigla, year, log_lambda, wedge, log_pib_pc

    v8: limpa _SP2002_REF ao inicio de cada cenario, para que a referencia
    de SP 2002 seja recomputada com o vofla correto para o theta atual.
    Sem essa limpeza, o cache populado pelo cenario Baseline (theta original)
    seria reutilizado pelos cenarios theta_2008 e theta_2017, tornando
    a normalizacao inconsistente com os novos valores de vofla.
    """
    _SP2002_REF.clear()   # v8: reset do cache por cenario

    frames = []
    for yr in years:
        print(f"    Ano {yr}...", end=" ", flush=True)
        results, log_lambda_df, y_df = run_level(yr, vsl_value, b_value, theta_value)

        ll = log_lambda_df.T.reset_index()
        ll.columns = ["cod_uf", "log_lambda"]
        ll["cod_uf"] = ll["cod_uf"].astype(int)

        wedge_col = "log_lambda - log_y_tilde"
        res = results[["cod_uf", "uf_sigla", wedge_col]].copy()
        res.rename(columns={wedge_col: "wedge"}, inplace=True)
        res["cod_uf"] = res["cod_uf"].astype(int)
        res["wedge"]  = pd.to_numeric(res["wedge"], errors="coerce")

        y_sub = y_df[["cod_uf", "pib_pc"]].copy()
        y_sub["cod_uf"]     = y_sub["cod_uf"].astype(int)
        y_sub["log_pib_pc"] = np.log(y_sub["pib_pc"].astype(float))

        df = res.merge(ll, on="cod_uf").merge(y_sub, on="cod_uf")
        df["year"] = yr
        frames.append(df)
        print("OK")

    return pd.concat(frames, ignore_index=True)


def compute_welfare_levels(year, vsl_value, b_value, theta_value=None):
    """
    Computa niveis de bem-estar para todos os estados com SP do proprio
    ano como referencia (lambda_SP = 100).

    Logica:
      - log_lambda_i e o log do bem-estar do estado i relativo a SP do ano.
      - lambda_index_i = exp(log_lambda_i) * 100  =>  SP = 100 por construcao.

    Retorna DataFrame com:
      cod_uf, uf_sigla, year, log_lambda, lambda_index, wedge, log_pib_pc, pib_pc
    """
    print(f"    Ano {year}  (ref = SP {year})...", end=" ", flush=True)
    results, log_lambda_df, y_df = run_level_natural_ref(year, vsl_value, b_value, theta_value)

    ll = log_lambda_df.T.reset_index()
    ll.columns    = ["cod_uf", "log_lambda"]
    ll["cod_uf"]  = ll["cod_uf"].astype(int)
    ll["lambda_index"] = np.exp(ll["log_lambda"].astype(float)) * 100.0  # SP = 100

    wedge_col = "log_lambda - log_y_tilde"
    res = results[["cod_uf", "uf_sigla", wedge_col]].copy()
    res.rename(columns={wedge_col: "wedge"}, inplace=True)
    res["cod_uf"] = res["cod_uf"].astype(int)
    res["wedge"]  = pd.to_numeric(res["wedge"], errors="coerce")

    y_sub = y_df[["cod_uf", "pib_pc"]].copy()
    y_sub["cod_uf"]     = y_sub["cod_uf"].astype(int)
    y_sub["log_pib_pc"] = np.log(y_sub["pib_pc"].astype(float))

    df = res.merge(ll, on="cod_uf").merge(y_sub, on="cod_uf")
    df["year"] = year
    print("OK")
    return df


# ==============================================================================
# 6. TAXAS DE CRESCIMENTO
# ==============================================================================

def compute_growth(panel, period):
    t_ini = period["t_ini"]
    t_fin = period["t_fin"]
    T_t   = period["T_t"]

    ini = panel[panel["year"] == t_ini][
        ["cod_uf", "uf_sigla", "log_lambda", "log_pib_pc", "wedge"]
    ].copy()
    fin = panel[panel["year"] == t_fin][
        ["cod_uf", "log_lambda", "log_pib_pc"]
    ].copy()

    df = ini.merge(fin, on="cod_uf", suffixes=("_ini", "_fin"))
    df["g_lambda"] = (1.0 / T_t) * (df["log_lambda_fin"] - df["log_lambda_ini"])
    df["g_gdp"]    = (1.0 / T_t) * (df["log_pib_pc_fin"] - df["log_pib_pc_ini"])
    df["T_t"]      = T_t
    df["periodo"]  = period["label"]

    sp_ini = panel[(panel["year"] == t_ini) & (panel["cod_uf"] == REF_UF_CODE)]
    sp_fin = panel[(panel["year"] == t_fin) & (panel["cod_uf"] == REF_UF_CODE)]
    if len(sp_ini) > 0 and len(sp_fin) > 0:
        g_sp_gdp = (1.0 / T_t) * (
            float(sp_fin["log_pib_pc"].iloc[0]) -
            float(sp_ini["log_pib_pc"].iloc[0])
        )
    else:
        g_sp_gdp = float("nan")

    df["g_welfare"] = df["g_lambda"] + g_sp_gdp
    return df, g_sp_gdp


# ==============================================================================
# 7. REGRESSOES DE CONVERGENCIA
# ==============================================================================

def ols_convergence(growth_df):
    y_vec = growth_df["g_lambda"].values.astype(float)
    x_vec = growth_df["log_lambda_ini"].values.astype(float)
    T_t   = float(growth_df["T_t"].iloc[0])
    n     = len(y_vec)

    X = np.column_stack([np.ones(n), x_vec])
    try:
        XtX_inv = np.linalg.inv(X.T @ X)
        bhat    = XtX_inv @ X.T @ y_vec
    except np.linalg.LinAlgError:
        return {k: float("nan") for k in
                ["ols_alpha", "ols_beta", "ols_se", "ols_pval",
                 "ols_r2", "ols_beta_impl_pct", "ols_half_life"]}

    alpha_hat, beta_hat = bhat
    resid  = y_vec - X @ bhat
    s2     = (resid @ resid) / max(n - 2, 1)
    se_b   = math.sqrt(max(s2 * XtX_inv[1, 1], 0.0))
    t_stat = beta_hat / se_b if se_b > 0 else float("nan")
    pval   = _t_pvalue(t_stat, df=n - 2) if not math.isnan(t_stat) else float("nan")

    ss_tot = ((y_vec - y_vec.mean()) ** 2).sum()
    r2     = 1.0 - (resid @ resid) / ss_tot if ss_tot > 0 else float("nan")

    arg = 1.0 + beta_hat * T_t
    if arg > 0:
        beta_impl = -math.log(arg) / T_t
        half_life = math.log(2.0) / beta_impl if beta_impl > 0 else float("nan")
    else:
        beta_impl = half_life = float("nan")

    return {
        "ols_alpha":           round(alpha_hat,       6),
        "ols_beta":            round(beta_hat,         6),
        "ols_se":              round(se_b,              6),
        "ols_pval":            round(pval,               4),
        "ols_r2":              round(r2,                 4),
        "ols_beta_impl_pct":   round(beta_impl * 100,   4) if not math.isnan(beta_impl) else float("nan"),
        "ols_half_life":       round(half_life,          2) if not math.isnan(half_life) else float("nan"),
    }


def nls_convergence(growth_df):
    y_vec = growth_df["g_lambda"].values.astype(float)
    x_vec = growth_df["log_lambda_ini"].values.astype(float)
    T_t   = float(growth_df["T_t"].iloc[0])

    ols   = ols_convergence(growth_df)
    b_pct = ols.get("ols_beta_impl_pct", float("nan"))
    b0    = max(b_pct / 100.0, 0.005) if not math.isnan(b_pct) else 0.02

    alpha_nls = beta_nls = se_b = float("nan")

    if SCIPY_OK:
        def nls_model(X, alpha, beta):
            x, T = X
            return alpha - ((1.0 - np.exp(-beta * T)) / T) * x
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                popt, pcov = curve_fit(
                    nls_model,
                    (x_vec, np.full(len(x_vec), T_t)),
                    y_vec,
                    p0=[0.05, b0],
                    maxfev=5000,
                    bounds=([-1.0, 1e-6], [1.0, 2.0]),
                )
            alpha_nls, beta_nls = popt
            se_b = math.sqrt(max(pcov[1, 1], 0.0))
        except Exception as exc:
            print(f"      scipy NLS nao convergiu ({exc}), tentando Gauss-Newton...")
            alpha_nls, beta_nls, se_b = _gauss_newton_nls(y_vec, x_vec, T_t, beta0=b0)
    else:
        alpha_nls, beta_nls, se_b = _gauss_newton_nls(y_vec, x_vec, T_t, beta0=b0)

    if math.isnan(beta_nls) or beta_nls <= 0:
        return {"nls_alpha": float("nan"), "nls_beta_pct": float("nan"),
                "nls_se_pct": float("nan"), "nls_half_life": float("nan")}

    return {
        "nls_alpha":     round(alpha_nls,      6),
        "nls_beta_pct":  round(beta_nls * 100, 4),
        "nls_se_pct":    round(se_b     * 100, 4),
        "nls_half_life": round(math.log(2.0) / beta_nls, 2),
    }


# ==============================================================================
# 8. LOOP PRINCIPAL — ANALISE DE ROBUSTEZ (referencia SP 2002)
# ==============================================================================

all_rows = []
all_raw  = []

print("\n" + "=" * 68)
print("ROBUSTNESS CHECK: SENSIBILIDADE AO VSL E AO FATOR DE DESCONTO (B)")
print("=" * 68)

for sc in SCENARIOS:
    sc_label  = sc["label"]
    sc_type   = sc["type"]
    vsl_val   = sc["vsl"]
    b_val     = sc["B"]
    theta_val = sc.get("theta", None)

    theta_str = f"{theta_val}" if theta_val is not None else f"{_THETA_BASE} (baseline)"
    print(f"\n{'-' * 68}")
    print(f"Cenario : {sc_label}")
    print(f"Tipo    : {sc_type}  |  VSL = {vsl_val:.4f} mi BRL  |  B = {b_val}  |  theta = {theta_str}")
    print(f"{'-' * 68}")

    panel = build_panel(vsl_val, b_val, theta_val, years=(2002, 2008, 2017))
    panel["scenario"]    = sc_label
    panel["vsl_value"]   = vsl_val
    panel["b_value"]     = b_val
    panel["theta_value"] = theta_val if theta_val is not None else _THETA_BASE
    all_raw.append(panel)

    wedge_yr = panel.groupby("year")["wedge"].mean().to_dict()
    print(f"\n  Wedge medio log(lambda/y_tilde) por ano:")
    for yr, wdg in sorted(wedge_yr.items()):
        print(f"    {yr}: {wdg:.4f}")

    for period in PERIODS:
        lbl = period["label"]
        T_t = period["T_t"]
        print(f"\n  Periodo {lbl} (T = {T_t} anos):")

        growth_df, g_sp_gdp = compute_growth(panel, period)

        mean_g_lambda       = growth_df["g_lambda"].mean()
        mean_g_welfare      = growth_df["g_welfare"].mean()
        mean_g_gdp          = growth_df["g_gdp"].mean()
        wedge_ini           = wedge_yr.get(period["t_ini"], float("nan"))
        wedge_fin           = wedge_yr.get(period["t_fin"], float("nan"))
        mean_log_lambda_ini = growth_df["log_lambda_ini"].mean()
        mean_log_lambda_fin = growth_df["log_lambda_fin"].mean()

        print(f"    Taxa crescimento lambda (relativo SP): {mean_g_lambda*100:.3f}% a.a.")
        print(f"    Taxa crescimento bem-estar (absoluta): {mean_g_welfare*100:.3f}% a.a.")
        print(f"    Taxa crescimento PIB pc   (media UF):  {mean_g_gdp*100:.3f}% a.a.")
        print(f"    Wedge crescimento (welfare - PIB):     {(mean_g_welfare - mean_g_gdp)*100:.3f} p.p.")
        print(f"    Wedge nivel: {wedge_ini:.4f} ({period['t_ini']}) -> {wedge_fin:.4f} ({period['t_fin']})")

        ols_r = ols_convergence(growth_df)
        print(f"    OLS: beta={ols_r['ols_beta']:.4f} (SE={ols_r['ols_se']:.4f}, p={ols_r['ols_pval']:.3f})"
              f"  beta_impl={ols_r['ols_beta_impl_pct']:.3f}%  meia-vida={ols_r['ols_half_life']:.1f} anos")

        nls_r = nls_convergence(growth_df)
        print(f"    NLS: beta={nls_r['nls_beta_pct']:.4f}% (SE={nls_r['nls_se_pct']:.4f}%)"
              f"  meia-vida={nls_r['nls_half_life']:.1f} anos")

        row = {
            # Identificacao
            "scenario":          sc_label,
            "scenario_type":     sc_type,
            "vsl_value":         round(vsl_val, 4),
            "b_value":           b_val,
            "theta_value":       theta_val if theta_val is not None else _THETA_BASE,
            "periodo":           lbl,
            "T_t":               T_t,
            # Log-lambda medio cross-seccional (referencia)
            "mean_log_lambda_ini": round(mean_log_lambda_ini, 4),
            "mean_log_lambda_fin": round(mean_log_lambda_fin, 4),
            # Wedge cross-seccional (nivel)
            "wedge_ini":         round(wedge_ini, 4),
            "wedge_fin":         round(wedge_fin, 4),
            # Taxas de crescimento (% a.a.)
            "g_welfare_pct":     round(mean_g_welfare * 100, 4),
            "g_gdp_pct":         round(mean_g_gdp     * 100, 4),
            "g_wedge_pp":        round((mean_g_welfare - mean_g_gdp) * 100, 4),
            # OLS beta-convergencia
            "ols_beta":          ols_r["ols_beta"],
            "ols_se":            ols_r["ols_se"],
            "ols_pval":          ols_r["ols_pval"],
            "ols_r2":            ols_r["ols_r2"],
            "ols_beta_impl_pct": ols_r["ols_beta_impl_pct"],
            "ols_half_life":     ols_r["ols_half_life"],
            # NLS beta-convergencia
            "nls_beta_pct":      nls_r["nls_beta_pct"],
            "nls_se_pct":        nls_r["nls_se_pct"],
            "nls_half_life":     nls_r["nls_half_life"],
        }
        all_rows.append(row)

# ==============================================================================
# 9. ANALISE DE NIVEL DE BEM-ESTAR — lambda SP do ano = 100
#
#    Para 2008: usa theta = 6.21 (PNAD 2008); referencia = SP 2008.
#    Para 2017: usa theta = 11.5 (PNAD 2017); referencia = SP 2017.
#
#    lambda_index_i = exp(log_lambda_i) * 100
#      => SP = 100 por construcao em cada ano.
#      => Estados com lambda_index > 100 tem bem-estar acima de SP.
#      => Estados com lambda_index < 100 tem bem-estar abaixo de SP.
#
#    v8: usa run_level_natural_ref com patch de set_main_moment_dic_from_folder,
#    garantindo que vofla seja recomputado com o theta calibrado para cada ano.
# ==============================================================================

print("\n" + "=" * 68)
print("ANALISE DE NIVEL: lambda SP do ano = 100 (theta calibrado por ano)")
print("=" * 68)

level_frames = []

for yr in LEVEL_YEARS:
    theta_yr = LEVEL_THETAS[yr]
    print(f"\n{'-' * 68}")
    print(f"Ano     : {yr}")
    print(f"Theta   : {theta_yr}  |  VSL = {_VSL_BASE:.4f} mi BRL  |  B = {_B_BASE}")
    print(f"Referencia: SP {yr}  (lambda_SP_{yr} = 100)")
    print(f"{'-' * 68}")

    df_lv = compute_welfare_levels(yr, _VSL_BASE, _B_BASE, theta_yr)

    # Identificacao do cenario
    df_lv["scenario"] = f"Level_{yr}"
    df_lv["theta"]    = theta_yr
    df_lv["vsl"]      = _VSL_BASE
    df_lv["B"]        = _B_BASE

    # Ranking por nivel de bem-estar (maior = melhor)
    df_lv = df_lv.sort_values("lambda_index", ascending=False).reset_index(drop=True)
    df_lv["rank_welfare"] = range(1, len(df_lv) + 1)

    # Estatisticas resumo
    lv_mean   = df_lv["lambda_index"].mean()
    lv_med    = df_lv["lambda_index"].median()
    lv_min    = df_lv["lambda_index"].min()
    lv_max    = df_lv["lambda_index"].max()
    lv_std    = df_lv["lambda_index"].std()
    print(f"\n  lambda_index (SP = 100):")
    print(f"    media={lv_mean:.2f}  mediana={lv_med:.2f}  dp={lv_std:.2f}"
          f"  min={lv_min:.2f}  max={lv_max:.2f}")
    print(f"  wedge medio: {df_lv['wedge'].mean():.4f}")

    # Top 5 e Bottom 5
    print(f"\n  Top 5 estados por lambda_index ({yr}):")
    for _, row in df_lv.head(5).iterrows():
        print(f"    {row['rank_welfare']:2d}. {row['uf_sigla']:3s}: "
              f"lambda_idx={row['lambda_index']:7.2f}  wedge={row['wedge']:.4f}")

    print(f"\n  Bottom 5 estados por lambda_index ({yr}):")
    for _, row in df_lv.tail(5).iterrows():
        print(f"    {row['rank_welfare']:2d}. {row['uf_sigla']:3s}: "
              f"lambda_idx={row['lambda_index']:7.2f}  wedge={row['wedge']:.4f}")

    level_frames.append(df_lv)

df_levels = pd.concat(level_frames, ignore_index=True)

# Cruzamento: comparacao entre 2002, 2008 e 2017
_cross_years = [yr for yr in [2002, 2008, 2017] if yr in df_levels["year"].unique()]

# Base: primeiro ano disponivel com uf_sigla
_base_yr = _cross_years[0]
df_cross = df_levels[df_levels["year"] == _base_yr][
    ["cod_uf", "uf_sigla", "lambda_index", "wedge", "log_pib_pc", "rank_welfare"]
].copy().rename(columns={
    "lambda_index":  f"lambda_index_{_base_yr}",
    "wedge":         f"wedge_{_base_yr}",
    "log_pib_pc":    f"log_pib_pc_{_base_yr}",
    "rank_welfare":  f"rank_welfare_{_base_yr}",
})

for yr in _cross_years[1:]:
    _tmp = df_levels[df_levels["year"] == yr][
        ["cod_uf", "lambda_index", "wedge", "log_pib_pc", "rank_welfare"]
    ].copy().rename(columns={
        "lambda_index": f"lambda_index_{yr}",
        "wedge":        f"wedge_{yr}",
        "log_pib_pc":   f"log_pib_pc_{yr}",
        "rank_welfare": f"rank_welfare_{yr}",
    })
    df_cross = df_cross.merge(_tmp, on="cod_uf", how="inner")

# Deltas entre pares de anos
_yr_pairs = [(a, b) for i, a in enumerate(_cross_years) for b in _cross_years[i+1:]]
for a, b in _yr_pairs:
    df_cross[f"delta_lambda_{a}_{b}"] = (
        df_cross[f"lambda_index_{b}"] - df_cross[f"lambda_index_{a}"]
    )
    df_cross[f"delta_rank_{a}_{b}"] = (
        df_cross[f"rank_welfare_{a}"] - df_cross[f"rank_welfare_{b}"]
    )

# Ordena pelo ultimo ano disponivel
df_cross = df_cross.sort_values(
    f"lambda_index_{_cross_years[-1]}", ascending=False
).reset_index(drop=True)

# Console: exibe comparacao do primeiro vs ultimo ano
_yr_first, _yr_last = _cross_years[0], _cross_years[-1]
print(f"\n  Comparacao de nivel {_yr_first} vs {_yr_last} (lambda SP do ano = 100):")
print(f"  {'UF':3s}  {f'idx_{_yr_first}':>10s}  {f'idx_{_yr_last}':>10s}  "
      f"{'delta':>8s}  {f'rank_{str(_yr_first)[-2:]}':>7s}  "
      f"{f'rank_{str(_yr_last)[-2:]}':>7s}  {'d_rank':>6s}")
print("  " + "-" * 68)
for _, r in df_cross.iterrows():
    print(f"  {r['uf_sigla']:3s}  "
          f"{r[f'lambda_index_{_yr_first}']:10.2f}  "
          f"{r[f'lambda_index_{_yr_last}']:10.2f}  "
          f"{r[f'delta_lambda_{_yr_first}_{_yr_last}']:+8.2f}  "
          f"{r[f'rank_welfare_{_yr_first}']:7.0f}  "
          f"{r[f'rank_welfare_{_yr_last}']:7.0f}  "
          f"{r[f'delta_rank_{_yr_first}_{_yr_last}']:+6.0f}")


# ==============================================================================
# 10. EXPORTAR — ANALISE DE ROBUSTEZ
# ==============================================================================

df_table = pd.DataFrame(all_rows)
df_raw   = pd.concat(all_raw, ignore_index=True)

path_csv  = os.path.join(OUTPUT_DIR, "robustness_v9_table.csv")
path_raw  = os.path.join(OUTPUT_DIR, "robustness_v9_raw.csv")
path_xlsx = os.path.join(OUTPUT_DIR, "robustness_v9_table.xlsx")

df_table.to_csv(path_csv, index=False)
df_raw.to_csv(path_raw,   index=False)
print(f"\nTabela de robustez salva em : {path_csv}")
print(f"Dados brutos de robustez em : {path_raw}")

try:
    with pd.ExcelWriter(path_xlsx, engine="openpyxl") as writer:
        df_table.to_excel(writer, sheet_name="Robustness",  index=False)
        df_raw.to_excel(  writer, sheet_name="Raw Panel",   index=False)
    print(f"Excel de robustez salvo em  : {path_xlsx}")
except Exception as exc:
    print(f"Excel de robustez nao gerado ({exc}). Instale openpyxl se necessario.")


# ==============================================================================
# 11. EXPORTAR — ANALISE DE NIVEL DE BEM-ESTAR
# ==============================================================================

path_level_xlsx = os.path.join(OUTPUT_DIR, "welfare_levels_v9.xlsx")
path_level_csv  = os.path.join(OUTPUT_DIR, "welfare_levels_v9.csv")

df_levels.to_csv(path_level_csv, index=False)
print(f"\nNiveis de bem-estar (CSV) em: {path_level_csv}")

try:
    with pd.ExcelWriter(path_level_xlsx, engine="openpyxl") as writer:

        # Uma aba por ano
        for yr in LEVEL_YEARS:
            df_yr = df_levels[df_levels["year"] == yr].copy()
            cols_yr = [
                "rank_welfare", "cod_uf", "uf_sigla", "year",
                "lambda_index", "log_lambda",
                "wedge", "log_pib_pc", "pib_pc",
                "theta", "vsl", "B",
            ]
            cols_yr = [c for c in cols_yr if c in df_yr.columns]
            df_yr   = df_yr[cols_yr].sort_values("rank_welfare")
            df_yr.to_excel(writer, sheet_name=f"Level_{yr}", index=False)

        # Aba combinada com todos os anos
        cols_combined = [
            "year", "rank_welfare", "cod_uf", "uf_sigla",
            "lambda_index", "log_lambda",
            "wedge", "log_pib_pc", "pib_pc",
            "theta", "vsl", "B", "scenario",
        ]
        cols_combined = [c for c in cols_combined if c in df_levels.columns]
        df_comb = df_levels[cols_combined].sort_values(["year", "rank_welfare"])
        df_comb.to_excel(writer, sheet_name="Combined", index=False)

        # Aba de comparacao entre todos os anos de nivel (2002, 2008, 2017)
        _base_cols = ["cod_uf", "uf_sigla"]
        _yr_cols   = []
        for yr in _cross_years:
            _yr_cols += [
                f"lambda_index_{yr}", f"wedge_{yr}",
                f"log_pib_pc_{yr}", f"rank_welfare_{yr}",
            ]
        _delta_cols = []
        for a, b in _yr_pairs:
            _delta_cols += [f"delta_lambda_{a}_{b}", f"delta_rank_{a}_{b}"]
        cols_cross = [c for c in _base_cols + _yr_cols + _delta_cols
                      if c in df_cross.columns]
        df_cross[cols_cross].to_excel(writer, sheet_name="Compare_all_years", index=False)

    print(f"Excel de niveis salvo em    : {path_level_xlsx}")
except Exception as exc:
    print(f"Excel de niveis nao gerado ({exc}). Instale openpyxl se necessario.")


# ==============================================================================
# 12. TABELA COMPACTA NO CONSOLE — ANALISE DE ROBUSTEZ
# ==============================================================================

print("\n" + "=" * 68)
print("TABELA COMPACTA — resultados para appendix/main text")
print("=" * 68)

COLS_COMPACT = [
    "scenario", "periodo",
    "wedge_ini", "wedge_fin",
    "g_welfare_pct", "g_gdp_pct", "g_wedge_pp",
    "ols_beta", "ols_se", "ols_half_life",
    "nls_beta_pct", "nls_half_life",
]

pd.set_option("display.max_columns", 20)
pd.set_option("display.width", 220)
print(df_table[COLS_COMPACT].to_string(index=False))

print("\n=== Concluido ===")
