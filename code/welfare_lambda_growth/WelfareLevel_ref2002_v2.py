#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Jul 18 13:02:11 2018

@author: thiagopereiralobo
"""


# Corrigir:
    # 'di.'
    # recalcular main moments


# ======================================================================================================================================================================================================================
# Lambstats: welfare level.
# ======================================================================================================================================================================================================================
import pandas as pd
import numpy as np
import math
import os
import sys



# ======================================================================================================================================================================================================================
# Data Transaltion Functions
# ======================================================================================================================================================================================================================

# Unidades da Federação - classificação 7805
def uf_var7850():
    var7850 = pd.DataFrame([[-1,"Não aplicável"],
                            [11, "Rondônia"],
                            [12, "Acre"],
                            [13, "Amazonas"],
                            [14, "Roraima"],
                            [15, "Pará"],
                            [16, "Amapá"],
                            [17, "Tocantins"],
                            [21, "Maranhão"],
                            [22, "Piauí"],
                            [23, "Ceará"],
                            [24, "Rio Grande do Norte"],
                            [25, "Paraíba"],
                            [26, "Pernambuco"],
                            [27, "Alagoas"],
                            [28, "Sergipe"],
                            [29, "Bahia"],
                            [31, "Minas Gerais"],
                            [32, "Espírito Santo"],
                            [33, "Rio de Janeiro"],
                            [35, "São Paulo"],
                            [41, "Paraná"],
                            [42, "Santa Catarina"],
                            [43, "Rio Grande do Sul"],
                            [50, "Mato Grosso do Sul"],
                            [51, "Mato Grosso"],
                            [52, "Goiás"],
                            [53, "Distrito Federal"],
                            [60, "Fora do país"],
                            [99, "Nao sabe"]],
    columns = ["codigo", "descricao"])
    return var7850



# ======================================================================================================================================================================================================================
# Welfare Parameters Functions
# ======================================================================================================================================================================================================================

def set_uf(year):
    uf = [["12", "Acre",                "AC", year, 1],
          ["27", "Alagoas",             "AL", year, 1],
          ["16", "Amapá",               "AP", year, 1],
          ["13", "Amazonas",            "AM", year, 1],
          ["29", "Bahia",               "BA", year, 1],
          ["23", "Ceará",               "CE", year, 1],
          ["53", "Distrito Federal",    "DF", year, 1],
          ["32", "Espírito Santo",      "ES", year, 1],
          ["52", "Goiás",               "GO", year, 1],
          ["21", "Maranhão",            "MA", year, 1],
          ["51", "Mato Grosso",         "MT", year, 1],
          ["50", "Mato Grosso do Sul",  "MS", year, 1],
          ["31", "Minas Gerais",        "MG", year, 1],
          ["15", "Pará",                "PA", year, 1],
          ["25", "Paraíba",             "PB", year, 1],
          ["41", "Paraná",              "PR", year, 1],
          ["26", "Pernambuco",          "PE", year, 1],
          ["22", "Piauí",               "PI", year, 1],
          ["33", "Rio de Janeiro",      "RJ", year, 1],
          ["24", "Rio Grande do Norte", "RN", year, 1],
          ["43", "Rio Grande do Sul",   "RS", year, 1],
          ["11", "Rondônia",            "RO", year, 1],
          ["14", "Roraima",             "RR", year, 1],
          ["42", "Santa Catarina",      "SC", year, 1],
          ["35", "São Paulo",           "SP", year, 1],
          ["28", "Sergipe",             "SE", year, 1],
          ["17", "Tocantins",           "TO", year, 1]
          ]
    
    uf = pd.DataFrame(uf, columns = ["code", "state", "uf", "year", "two_files"])
    return uf


def define_parameters(uf, JKParameters):
    
    # parameters
    beta    = 0.99
    epsilon = 1.0           # Frisch elasticity
    ee      = (1+epsilon)/epsilon
    g       = 0.013                # Avg Growth 2002-2017 Brazil alternative J&K hypothesis = 0.042
    theta = 6.219061 # see script replication_2002_main_moments (value for 2002)
    ValueofLife = pd.DataFrame(uf[["state", "uf", "code"]])
    ValueofLife = ValueofLife.assign(ValueofLife = 1.31 * 1.77)
        

    # vectors
    a_grid = np.linspace(1, 100, 100, dtype = int)
    StartAge    = 1
    MaxAge      = 100
   
    a = 0
    betaToTheA = np.zeros(len(a_grid))
    for a in range(len(a_grid)):
        betaToTheA[a] = beta**(a)

    return a_grid,beta, betaToTheA, epsilon, ee, g,MaxAge, StartAge, theta, ValueofLife


def define_parameters_bkp(uf, JKParameters):
    if JKParameters != "Brasil":

        if JKParameters == "BetaBrasil": beta = 0.96
        else: beta = 0.99

        if JKParameters == "EpsilonBrasil": epsilon = 0.246 
        else: epsilon = 1.0           # Frisch elasticity
        ee      = (1+epsilon)/epsilon

        if JKParameters == "ConsumptionGrowthBrasil": g = 0.05
        else: g = 0.02                # J&K hypothesis

        theta   = 14.172748       # From Peter Klenow (no script available or found)    

        ValueofLife = pd.DataFrame(uf[["state", "uf", "code"]])
        if JKParameters == "VSLBrasil": ValueofLife = ValueofLife.assign(ValueofLife = 1.31 * 1.77)
        else: ValueofLife = ValueofLife.assign(ValueofLife = 6 * 1.77) # Value of Life (source: PCE from St.Louis Fed) * exchange rate dec-31st-2007

    elif JKParameters  == "Brasil":
        beta    = 0.99
        theta   = 14.172748       # From Peter Klenow (no script available or found)    
        epsilon = 2.48           # Frisch elasticity
        ee      = (1+epsilon)/epsilon
        g       = 0.013                # Avg Growth 2002-2017 Brazil alternative J&K hypothesis = 0.042
        ValueofLife = pd.DataFrame(uf[["state", "uf", "code"]])
        ValueofLife = ValueofLife.assign(ValueofLife = 1.31 * 1.77) # Value of Life (source: PCE from St.Louis Fed) * exchange rate dec-31st-2007        


    a_grid = np.linspace(1, 100, 100, dtype = int)
    StartAge    = 1
    MaxAge      = 100
   
    a = 0
    betaToTheA = np.zeros(len(a_grid))
    for a in range(len(a_grid)):
        betaToTheA[a] = beta**(a)

    return a_grid,beta, betaToTheA, epsilon, ee, g,MaxAge, StartAge, theta, ValueofLife


# =============================================================================
# Welfare uBar Funcrions
# =============================================================================
def print_iniate_u_bar():
    print("-" * 80)
    print("Iniate compute u_bar...")


def print_VSL(StateMain, c_barRefYear, ValueofLife, ValueofLife_utils):
    print("State of reference:", StateMain[0])
    print("c_barRef  =", "{:,.2f}".format(c_barRefYear["c_barRefYear"][np.where(c_barRefYear["cod_uf"] == StateMain[2])[0][0]]))
    print("VSL       =", "{:,.2f}".format(ValueofLife["Value_of_Life"][np.where(ValueofLife["code"] == StateMain[2])[0][0]]))
    print("VLS_utils =", "{:,.2f}".format(ValueofLife_utils["VSL_utils"][np.where(ValueofLife_utils["code"] == StateMain[2])[0][0]]))
    print("PS: same info are available for all states.")


def print_end_ubar(__u_bar, __StateMain):
    print("This computation yields u_bar = ", np.round(__u_bar["u_bar"][np.where(__u_bar["code"] == __StateMain[2])[0][0]], 4))
    print("... u_bar computation ended.")
    print("-" * 80)


def compute_utility(__mainmoments_dic, __c_barRefYear, __var01, __var02):
    header= []
    data = np.zeros((100, len(__c_barRefYear)))
    j = 0
    for i in __mainmoments_dic:
        data[:,j] = __mainmoments_dic[i][__var01] + __mainmoments_dic[i][__var02]
        header.append(i)
        j = j + 1    
    data = pd.DataFrame(data, columns = header)
    return data


def compute_value_of_life_relative_to_cbar(__ValueofLife, __c_barRefYear):
    __ValueofLife["code"] = __ValueofLife["code"].astype(int)
    __ValueofLife = __ValueofLife[["uf", "code", "ValueofLife"]]
    __ValueofLife = __ValueofLife.join(__c_barRefYear[["cod_uf", "state", "consumption_pc", "gov_exp_pc", "c_barRefYear"]].set_index("cod_uf"), lsuffix = "__ValueofLife", rsuffix = "__c_barRefYear", on = "code")
    __ValueofLife = __ValueofLife.assign(Value_of_Life = (__ValueofLife["ValueofLife"] * (10**6)) / __ValueofLife["c_barRefYear"])
    __ValueofLife = __ValueofLife[["code", "state", "uf", "Value_of_Life"]]
    __ValueofLife = __ValueofLife[["uf", "code", "Value_of_Life"]]
    return __ValueofLife


def compute_value_of_life_utils(ValueofLife, u_prime40):
    ValueofLife_utils = ValueofLife.join(u_prime40.set_index("code"), lsuffix = "__ValueofLife", rsuffix = "__u_prime40", on = "code")
    ValueofLife_utils = ValueofLife.assign(VSL_utils = ValueofLife_utils["Value_of_Life"] * ValueofLife_utils["u_prime"])
    return ValueofLife_utils


def compute_Sa_Ref(__StartAge, __MaxAge, __uf, __mainmoments_dic):
    ages    = list(range(__StartAge -1, __MaxAge, 1))
    header  = []
    Sa_Ref  = np.zeros((len(ages), len(__uf)))
    for j, i in enumerate(__mainmoments_dic):
        Sa_Ref[:,j] = __mainmoments_dic[i]["Sa"][ages]/__mainmoments_dic[i]["Sa"][__StartAge -1]
        header.append(i)
    Sa_Ref = pd.DataFrame(Sa_Ref, columns = header)
    Sa_Ref = Sa_Ref.set_index([ages])    
    return Sa_Ref


def compute_V_tilde(beta, StartAge, MaxAge, uf, mainmoments_dic, util_a, Sa_Ref):
    ages    = list(range(StartAge -1, MaxAge, 1))
    T       = len(ages)
    t       = T
    t       = list(range(0, T, 1))
    a           = 0
    header      = []
    sum_Sa_Ref  = np.zeros((len(uf), 1))
    V_tilde     = np.zeros((len(uf), 1))
    for j, i in enumerate(mainmoments_dic):
        for a in range(len(ages)):
            sum_Sa_Ref[j]    = sum_Sa_Ref[j] + (beta**t[a] * Sa_Ref[i][StartAge-1+a])
            V_tilde[j]       = V_tilde[j] + (beta**t[a]) * util_a[i][StartAge -1+a] * Sa_Ref[i][StartAge-1+a]
        header.append(i)
#        print("Check V_tilde - state ", i, " V_tilde = ", V_tilde[j]) 
        '''
        Print above serves the purpose to check this rather non ortodox code ... 
        '''
    sum_Sa_Ref = pd.DataFrame(sum_Sa_Ref, columns = ["Sum_Sa"])
    sum_Sa_Ref = sum_Sa_Ref.set_index([header])
    sum_Sa_Ref = sum_Sa_Ref.reset_index(drop= False)
    sum_Sa_Ref.columns = ["code", "Sum_Sa"]
    sum_Sa_Ref["code"] = sum_Sa_Ref["code"].astype(int)
    uf["code"] = uf["code"].astype(int)    
    sum_Sa_Ref = pd.merge(sum_Sa_Ref, uf, how= "left", on= "code")
    V_tilde = pd.DataFrame(V_tilde, columns = ["V_tilde"])
    V_tilde = V_tilde.set_index([header])
    V_tilde = V_tilde.reset_index(drop= False)
    V_tilde.columns = ["code", "V_tilde"]
    V_tilde["code"] = V_tilde["code"].astype(int)
    V_tilde = pd.merge(V_tilde, uf, how= "left", on= "code")
    V_tilde["code"] = V_tilde["code"].astype(int)

    return V_tilde, sum_Sa_Ref


def compute_u_prime40(uf, mainmoments_dic, StartAge, var01):
    header      = []
    u_prime40   = np.zeros((1,27))
    j = 0
    for i in mainmoments_dic:
        u_prime40[0, j] = 1 / mainmoments_dic[str(i)][var01][StartAge - 1]
        header.append(i)
        j = j + 1
    u_prime40 = pd.DataFrame(u_prime40, columns = header)
    u_prime40 = u_prime40.T
    u_prime40.reset_index(level=0, inplace=True)
    u_prime40.columns= ["code", "u_prime"]
#    u_prime40 = u_prime40.join(uf.set_index("uf"), lsuffix = "u_prime", rsuffix = "__uf", on = "index")
    u_prime40["code"] =     u_prime40["code"].astype(int)    
    uf["code"] =     uf["code"].astype(int)
    u_prime40 = pd.merge(u_prime40, uf, how="left", on = "code")

    u_prime40.columns = ["code", "u_prime", "state", "uf", "year", "two_files"]
    u_prime40 = u_prime40[["code", "uf", "state", "u_prime"]]
    u_prime40.loc[:, "code"] = u_prime40["code"].astype(int)
    return u_prime40


def compute_ubar(silent_mode, year, uf, StateMain, mainmoments_dic, c_barRefYear, JKParameters):
    
    if silent_mode == "on": print_iniate_u_bar()
    
    a_grid,beta, betaToTheA, epsilon, ee, g,MaxAge, StartAge, theta, ValueofLife = define_parameters(uf, JKParameters)    

    StartAge, MaxAge, u_bar= 40, 100, np.zeros(len(uf))

    # =========================================================================
    # Compute Lifetime Utility and Marginal utility at 40's
    # =========================================================================
    util_a = compute_utility(mainmoments_dic, c_barRefYear, "logca", "vofla")
    if not StartAge == 40: StartAge = 40
    u_prime40 = compute_u_prime40(uf, mainmoments_dic, StartAge, "ca")

    # =========================================================================
    # Converting VSL into consumption units as in mainmoments80 (note from J&K)
    # =========================================================================
    ValueofLife = compute_value_of_life_relative_to_cbar(ValueofLife, c_barRefYear)
    ValueofLife_utils = compute_value_of_life_utils(ValueofLife, u_prime40)
    
    if silent_mode == "on": print_VSL(StateMain, c_barRefYear, ValueofLife, ValueofLife_utils)
    
    # =========================================================================
    # Compute Value of Life => here it is u_bar!!!! (not VSL)
    # =========================================================================
    Sa_Ref  = compute_Sa_Ref(StartAge, MaxAge, uf, mainmoments_dic)
    V_tilde, sum_Sa_Ref = compute_V_tilde(beta, StartAge, MaxAge, uf, mainmoments_dic, util_a, Sa_Ref)

    u_bar = ValueofLife_utils.join(V_tilde.set_index("code"), lsuffix = "ValueofLife_utils", rsuffix = "V_tilde", on = "code")
    u_bar = u_bar.join(sum_Sa_Ref.set_index("code"), lsuffix = "u_bar", rsuffix = "sum_Sa_Ref", on = "code")
    u_bar = u_bar.assign(u_bar = (u_bar["VSL_utils"] - u_bar["V_tilde"])/u_bar["Sum_Sa"])
    u_bar = u_bar[["code", "uf", "u_bar", "VSL_utils", "V_tilde", "Sum_Sa"]]

    if silent_mode == "on": print_end_ubar(u_bar, StateMain)
    
    return u_bar


# ======================================================================================================================================================================================================================
# Main Moments
# ======================================================================================================================================================================================================================

def join_uf_tables(__data01, __data02, __unique):
    __data01 = __data01.join(__data02.set_index(__unique), rsuffix = "__data01" , lsuffix = "__data02" , on = __unique)
    return __data01


def compute_c_barRefYear(C, G):
    c_barRefYear    = uf_var7850()
    c_barRefYear    = c_barRefYear.rename(columns = {"codigo":"cod_uf", "descricao":"state"})    
    c_barRefYear    = join_uf_tables(c_barRefYear, C[["cod_uf", "consumption_pc"]], "cod_uf")
    c_barRefYear    = join_uf_tables(c_barRefYear, G[["cod_uf", "gov_exp_pc"]], "cod_uf")
    c_barRefYear    = c_barRefYear.assign( c_barRefYear = c_barRefYear["consumption_pc"] + c_barRefYear["gov_exp_pc"])
    uf = set_uf("2008")[["code", "uf"]] # I need only because I need the "uf" columns
    uf["code"] = uf["code"].astype(int)
    c_barRefYear    = c_barRefYear.join(uf.set_index("code"), rsuffix = "c_barRefYear", lsuffix = "uf", on = "cod_uf")
    return c_barRefYear


def set_consumption_pc(silent_mode, data, variable_name):
    if silent_mode == "off":
        if variable_name == "Share full income (per capita)":     print("Consumption per capita currently using :", variable_name, ".")
        if variable_name == "Share money income (per capita)":    print("Consumption per capita currently using :", variable_name, ".")
    data = data.assign(consumption_pc = data[variable_name] * data["pib_pc"])
    return data


def set_private_expenditure(silent_mode, year, ry, share_type= "consump_share_full_income"):

    folder  = f'/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/output/dados_processados/{year}/main_moments/'

    C       = pd.read_csv(folder + "data_share.csv", sep= ';', decimal= "," if year == 2017 else ".")
    
    # identificar colunas object
    cols_obj = C.select_dtypes(include="object").columns

    # converter para float (troca vírgula por ponto)
    for col in cols_obj:
        C[col] = (
            C[col]
            .str.replace(",", ".", regex=False)
            .astype(float)
        )
    
    C       = C.rename(columns = {"cod_uf":"uf",
                                  "cons_pc_anual":"consump_pc_anual",
                                  "cons_share_total":"consump_share_full_income",
                                  "cons_share_monetary":"consump_share_monetary_income",
                                  "renda_disp_pc_anual":"full_income_pc",
                                  "renda_mon_pc_anual":"monetary_income_pc"})
        
    # mapa sigla UF -> código IBGE
    map_uf_to_cod = {
        "RO": 11, "AC": 12, "AM": 13, "RR": 14, "PA": 15, "AP": 16, "TO": 17,
        "MA": 21, "PI": 22, "CE": 23, "RN": 24, "PB": 25, "PE": 26, "AL": 27,
        "SE": 28, "BA": 29, "MG": 31, "ES": 32, "RJ": 33, "SP": 35,
        "PR": 41, "SC": 42, "RS": 43, "MS": 50, "MT": 51, "GO": 52, "DF": 53}

        # criar cod_uf a partir da sigla
    C["cod_uf"] = C["uf"].replace(map_uf_to_cod).astype(int)    

    # C= C[["cod_uf", "consump_pc_anual", "consump_share_full_income", "consump_share_monetary_income"]]
    C= C[["cod_uf", "consump_pc_anual", "consump_share_full_income"]]
    
    C.loc[:, "cod_uf"] = C["cod_uf"].astype(int)
    
    C = C.join(ry.set_index("cod_uf")["pib_pc"], rsuffix = "C", lsuffix = "__ry", on = "cod_uf")
    
    C = set_consumption_pc(silent_mode, C, share_type)

    return C


def governement_expenditure(year):
    folder= f'/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/input/ipea/{year}/'
    G = pd.read_excel(folder + f'dados_ipea_{year}.xlsx').rename(columns= {"uf_code":"cod_uf", "uf_name":"uf"})
    G = G.assign(gov_exp_pc = ( G["despesas_correntes"] + G["transf"] )/ G["pop"] )    
    G = G[["cod_uf", "uf", "gov_exp_pc"]]
    return G


def set_main_moment_dic_from_folder(year):
    
    path= f'/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/output/main_moments/full_income/{year}/'
    
    mainmoments_dic = {}

    # mapa IBGE: código -> sigla
    map_cod_uf_sigla = {
        "11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO",
        "21": "MA", "22": "PI", "23": "CE", "24": "RN", "25": "PB", "26": "PE", "27": "AL",
        "28": "SE", "29": "BA",
        "31": "MG", "32": "ES", "33": "RJ", "35": "SP",
        "41": "PR", "42": "SC", "43": "RS",
        "50": "MS", "51": "MT", "52": "GO", "53": "DF"
    }

   # ≠ 2017: nome do estado -> sigla
    map_estado_sigla = {
        "Acre": "AC", "Alagoas": "AL", "Amapá": "AP", "Amazonas": "AM",
        "Bahia": "BA", "Ceara": "CE", "Distrito Federal": "DF",
        "Espírito Santo": "ES", "Goiás": "GO", "Maranhão": "MA",
        "Mato Grosso": "MT", "Mato Grosso do Sul": "MS",
        "Minas Gerais": "MG", "Para" : "PA", "Paraíba": "PB",
        "Paraná": "PR", "Pernambuco": "PE", "Piauí": "PI",
        "Rio de Janeiro": "RJ", "Rio Grande do Norte": "RN",
        "Rio Grande do Sul": "RS", "Rondônia": "RO", "Roraima": "RR",
        "Santa Catarina": "SC", "São Paulo": "SP",
        "Sergipe": "SE", "Tocantins": "TO"
    }

    # mainmoments.keys()

    for fname in os.listdir(path):
        if fname.startswith("main_moments_"):

            raw_key = fname.replace("main_moments_", "").rsplit(".", 1)[0]

            key = map_estado_sigla.get(raw_key, raw_key)
            file_path = os.path.join(path, f"main_moments_{raw_key}.csv")
            sep = ","

#            if year == 2017:
#                key = map_cod_uf_sigla.get(raw_key, raw_key)
#                file_path = os.path.join(path, f"main_moments_{raw_key}.csv")
#                sep = ","
#            else:
#                key = map_estado_sigla.get(raw_key, raw_key)
#                file_path = os.path.join(path, f"main_moments_{raw_key}.csv")
#                sep = ","

            mainmoments_dic[key] = pd.read_csv(file_path, sep=sep)

    return mainmoments_dic


# ======================================================================================================================================================================================================================
# Auxiliary functions
# ======================================================================================================================================================================================================================

def set_object(__rows, __header):
    var01 = pd.DataFrame(np.zeros((__rows, len(__header))), columns = __header)
    return var01


# ======================================================================================================================================================================================================================
# Count for negative flow utility
# ======================================================================================================================================================================================================================
def compute_negative_utility(header, a_grid, u_flow):
    neg_util = pd.DataFrame(0, index=["u_flo", "Vmain"], columns=header, dtype=float)

    for i in header:
        neg_util.loc["u_flo", i] = int((u_flow[i].loc[a_grid] < 0).sum())
        # "Vmain" será preenchido depois, quando Vmain for calculado

    return neg_util


# ======================================================================================================================================================================================================================
# Build main results vector
# ======================================================================================================================================================================================================================

def build_results(header, T, KeyFacts, lambd, y_tilde, log_lambda, log_y_tilde,
                  termLE, termCY, terml, termC_ineq, terml_ineq):

    index_name = ["lambda", "y_tilde", "log_lambda - log_y_tilde",
                  "termLE", "termCY", "terml", "termC_ineq", "terml_ineq"]

    results_num = pd.DataFrame(np.nan, index=index_name, columns=header, dtype=float)

    for i in header:
        lam_i   = lambd[i].iloc[0]
        ytil_i  = y_tilde[i].iloc[0]
        ll_i    = log_lambda[i].iloc[0]
        ly_i    = log_y_tilde[i].iloc[0]

        results_num.loc["lambda", i]                   = lam_i * 100
        results_num.loc["y_tilde", i]                  = ytil_i * 100
        results_num.loc["log_lambda - log_y_tilde", i] = ll_i - ly_i
        results_num.loc["termLE", i]                   = termLE[i].iloc[0]
        results_num.loc["termCY", i]                   = termCY[i].iloc[0]
        results_num.loc["terml", i]                    = terml[i].iloc[0]
        results_num.loc["termC_ineq", i]               = termC_ineq[i].iloc[0]
        results_num.loc["terml_ineq", i]               = terml_ineq[i].iloc[0]

    # Transpor e ordenar por lambda (numérico)
    results_num = results_num.T.sort_values(by="lambda", ascending=False)

    # Formatar (mantendo strings apenas no final)
    results = results_num.copy()
    results["lambda"]   = results["lambda"].map(lambda x: f"{x:.1f}")
    results["y_tilde"]  = results["y_tilde"].map(lambda x: f"{x:.1f}")
    results["log_lambda - log_y_tilde"] = results["log_lambda - log_y_tilde"].map(lambda x: f"{x:.3f}")
    for col in ["termLE", "termCY", "terml", "termC_ineq", "terml_ineq"]:
        results[col] = results[col].map(lambda x: f"{x:.3f}")

    return results


# ======================================================================================================================================================================================================================
# Welfare Lambda: summary 
# ======================================================================================================================================================================================================================

def print_summary_table(data_la, data_laZ, data_la2, data_la2Z, data_vofla, data_voflaZ, u_flow, u_flowZ, a_grid, StateMain, uf):
    silent_mode = input("Wish to show detailed data for a state (y/n): ")
    if silent_mode =="y":
        wish_to_continue = "y"
        while wish_to_continue == "y":
            i       = input("Type UF code (SP, AC, AM and so on):")
            year    = uf["ref_year" if "ref_year" in uf.columns else "year"][np.where(uf["uf"] == i)[0][0]]

            if "ref_year" in uf.columns: print("Data below corresponds to", i, "year ",  StateMain[3], "and Z variable corresponds to", i, "year", year, ".")
            else: print("Data below corresponds to", i, "and Z variable corresponds", StateMain[0], "- both in", year, ".")
            
            print("-"*95)
            print("|", "Age",
                  "|", " "*(7-len("la")),      "la",
                  "|", " "*(7-len("laZ")),     "laZ",
                  "|", " "*(7-len("la2")),     "la2",
                  "|", " "*(7-len("la2Z")),    "la2Z",
                  "|", " "*(7-len("vofla")),   "vofla",
                  "|", " "*(7-len("voflaZ")),  "voflaZ",
                  "|", " "*(7-len("u_flow")),  "u_flow",
                  "|", " "*(7-len("u_flowZ")), "u_flowZ",
                  "|")
            print("-"*95)

            for j in a_grid:
                print("|", int(j)," "*(5 - len(str(j))),
                      "|", " "*(7 - len(str("{0:.4f}".format(data_la[i][j])))),                                                  "{0:.4f}".format(data_la[i][j]), 
                      "|", " "*(7 - len(str("{0:.4f}".format(data_laZ["la" if len(data_laZ.columns) == 1 else i][j])))),         "{0:.4f}".format(data_laZ["la" if len(data_laZ.columns) == 1 else i][j]),
                      "|", " "*(7 - len(str("{0:.4f}".format(data_la2[i][j])))),                                                 "{0:.4f}".format(data_la2[i][j]),
                      "|", " "*(7 - len(str("{0:.4f}".format(data_la2Z["la2" if len(data_la2Z.columns) == 1 else i][j])))),      "{0:.4f}".format(data_la2Z["la2" if len(data_la2Z.columns) == 1 else i][j]),
                      "|", " "*(7 - len(str("{0:.4f}".format(data_vofla[i][j])))),                                               "{0:.4f}".format(data_vofla[i][j]),
                      "|", " "*(7 - len(str("{0:.4f}".format(data_voflaZ["vofla" if len(data_voflaZ.columns) == 1 else i][j])))),"{0:.4f}".format(data_voflaZ["vofla" if len(data_voflaZ.columns) == 1 else i][j]),
                      "|", " "*(7 - len(str("{0:.4f}".format(u_flow[i][j])))),                                                   "{0:.4f}".format(u_flow[i][j]),
                      "|", " "*(7 - len(str("{0:.4f}".format(u_flowZ[StateMain[1] if len(u_flowZ.columns) == 1 else i][j])))),   "{0:.4f}".format(u_flowZ[StateMain[1] if len(u_flowZ.columns) == 1 else i][j]),
                      "|")

            wish_to_continue = input("Wish to print another state (y or n):")
            print("-"*95)

        if wish_to_continue == "n":
            print("Silent mode on (detailed data not showed).")


# ======================================================================================================================================================================================================================
# Main functions
# ======================================================================================================================================================================================================================

def set_main_state(__change_state, __year):
    if __change_state == "y":
        state = input("Write state's full name: ")
        uf = set_uf(__year)
        StateMain = [state, uf["uf"][np.where(uf["state"] == state)[0][0]], uf["code"][np.where(uf["state"] == state)[0][0]], __year, 1]
    else: StateMain = ["São Paulo", "SP", 35, __year, 1]
    return StateMain


def set_agregate_and_bar_variables(silent_mode, year, uf, StateMain, mainmoments_dic, share_type, JKParameters):

    folder= f'/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/input/ipea/{year}/'
    
    y = pd.read_excel(folder + f'dados_ipea_{year}.xlsx').rename(columns= {"uf_code":"cod_uf", "uf_name":"uf"})
    y["pib_pc"] = (y["pib"] / y["pop"]) * 1000    
    y = y[["cod_uf", "uf", "pib_pc"]]
            
    C               = set_private_expenditure(silent_mode, year, y, share_type)
    G               = governement_expenditure(year)
    c_barRefYear    = compute_c_barRefYear(C, G)[1:28].reset_index(drop = True)
    
    u_bar           = compute_ubar(silent_mode, year, uf, StateMain, mainmoments_dic, c_barRefYear, JKParameters)
    
    return y, C, G, c_barRefYear, u_bar



# ======================================================================================================================================================================================================================
# Building vector for state of reference
# Label Z 
# ======================================================================================================================================================================================================================

def set_data_of_reference(mainmoments_dic, StateMain, y, c_barRefYear):
    data_ref                = mainmoments_dic[str(StateMain[2])]
    data_caZ                = pd.DataFrame(data_ref["ca"], columns = ["ca"])
    data_logcaZ             = pd.DataFrame(data_ref["logca"], columns = ["logca"])
    data_logca2Z            = pd.DataFrame(data_ref["logca2"], columns = ["logca2"])
    data_laZ                = pd.DataFrame(data_ref["la"], columns = ["la"])
    data_la2Z               = pd.DataFrame(data_ref["la2"], columns = ["la2"])
    data_voflaZ             = pd.DataFrame(data_ref["vofla"], columns = ["vofla"])
    data_saZ                = pd.DataFrame(data_ref["sa"], columns = ["sa"])
    data_SaZ                = pd.DataFrame(data_ref["Sa"], columns = ["Sa"])
    data_yZ                 = y["pib_pc"][np.where(y["uf"] == StateMain[1])[0][0]]
    data_c_bar_RefYearZ     = c_barRefYear["c_barRefYear"][np.where(c_barRefYear["cod_uf"] == StateMain[2])[0][0]]
    return data_ref, data_caZ, data_logcaZ, data_logca2Z, data_laZ, data_la2Z, data_voflaZ, data_saZ, data_SaZ, data_yZ, data_c_bar_RefYearZ


# ======================================================================================================================================================================================================================
# Building vector for all states  ('main states')
# ======================================================================================================================================================================================================================

def set_lists_to_append():
    var01, var02, var03, var04, var05, var06, var07, var08, var09, var10, var11, var12 = [], [], [], [], [], [], [], [], [], [], [], []
    return var01, var02, var03, var04, var05, var06, var07, var08, var09, var10, var11, var12


def set_data_vector_to_DataFrame(StateMain, mainmoments_dic, y, data_c_bar_RefYearZ, data_ca, data_la, data_la2, data_logca, data_logca2, data_vofla, data_sa, data_Sa, data_y, data_yCtry, data_c_barRefYear, header):
    for i in mainmoments_dic:
        data_ca.append(mainmoments_dic[i]["ca"])
        data_la.append(mainmoments_dic[i]["la"])
        data_la2.append(mainmoments_dic[i]["la2"])
        data_logca.append(mainmoments_dic[i]["logca"])
        data_logca2.append(mainmoments_dic[i]["logca2"])
        data_vofla.append(mainmoments_dic[i]["vofla"])
        data_sa.append(mainmoments_dic[i]["sa"])
        data_Sa.append(mainmoments_dic[i]["Sa"])
        data_y.append(float(y.loc[y["cod_uf"] == int(i), "pib_pc"].iloc[0]))
        data_yCtry.append(float(y.loc[y["cod_uf"] == int(i), "pib_pc"].iloc[0]))
        data_c_barRefYear.append(data_c_bar_RefYearZ if isinstance(data_c_bar_RefYearZ, float) else data_c_bar_RefYearZ["c_barRefYear"][np.where(data_c_bar_RefYearZ["uf"] == StateMain[1])[0][0]])
        header.append(i)
    return data_ca, data_la, data_la2, data_logca, data_logca2, data_vofla, data_sa, data_Sa, data_y, data_yCtry, data_c_barRefYear, header


def set_DataFrame_header(data_ca, data_la, data_la2, data_logca, data_logca2, data_vofla, data_sa, data_Sa, data_y, data_yCtry, data_c_barRefYear, header):
    data_ca.columns             = header
    data_la.columns             = header
    data_la2.columns            = header
    data_logca.columns          = header
    data_logca2.columns         = header
    data_vofla.columns          = header
    data_sa.columns             = header
    data_Sa.columns             = header
    data_y.columns              = header
    data_yCtry.columns          = header
    data_c_barRefYear.columns   = header
    return data_ca, data_la, data_la2, data_logca, data_logca2, data_vofla, data_sa, data_Sa, data_y, data_yCtry, data_c_barRefYear


def set_variables_as_DataFrame(data_ca, data_la, data_la2, data_logca, data_logca2, data_vofla, data_sa, data_Sa, data_y, data_yCtry, data_c_barRefYear, header):
    data_ca             = pd.DataFrame(pd.DataFrame(data_ca).T)
    data_la             = pd.DataFrame(pd.DataFrame(data_la).T)
    data_la2            = pd.DataFrame(pd.DataFrame(data_la2).T)
    data_logca          = pd.DataFrame(pd.DataFrame(data_logca).T)
    data_logca2         = pd.DataFrame(pd.DataFrame(data_logca2).T)
    data_vofla          = pd.DataFrame(pd.DataFrame(data_vofla).T)
    data_sa             = pd.DataFrame(pd.DataFrame(data_sa).T)
    data_Sa             = pd.DataFrame(pd.DataFrame(data_Sa).T)
    data_y              = pd.DataFrame(pd.DataFrame(data_y).T)
    data_yCtry          = pd.DataFrame(pd.DataFrame(data_yCtry).T)
    data_c_barRefYear   = pd.DataFrame(pd.DataFrame(data_c_barRefYear).T)
    data_ca, data_la, data_la2, data_logca, data_logca2, data_vofla, data_sa, data_Sa, data_y, data_yCtry, data_c_barRefYear = set_DataFrame_header(data_ca, data_la, data_la2, data_logca, data_logca2, data_vofla, data_sa, data_Sa, data_y, data_yCtry, data_c_barRefYear, header)
    return data_ca, data_la, data_la2, data_logca, data_logca2, data_vofla, data_sa, data_Sa, data_y, data_yCtry, data_c_barRefYear


def set_data_for_main_states(StateMain, mainmoments_dic, y, data_c_bar_RefYearZ):
    data_ca, data_la, data_la2, data_logca, data_logca2, data_vofla, data_sa, data_Sa, data_y, data_yCtry, data_c_barRefYear, header    = set_lists_to_append()
    data_ca, data_la, data_la2, data_logca, data_logca2, data_vofla, data_sa, data_Sa, data_y, data_yCtry, data_c_barRefYear, header    = set_data_vector_to_DataFrame(StateMain, mainmoments_dic, y, data_c_bar_RefYearZ, data_ca, data_la, data_la2, data_logca, data_logca2, data_vofla, data_sa, data_Sa, data_y, data_yCtry, data_c_barRefYear, header)
    data_ca, data_la, data_la2, data_logca, data_logca2, data_vofla, data_sa, data_Sa, data_y, data_yCtry, data_c_barRefYear            = set_variables_as_DataFrame(data_ca, data_la, data_la2, data_logca, data_logca2, data_vofla, data_sa, data_Sa, data_y, data_yCtry, data_c_barRefYear, header)
    return data_ca, data_la, data_la2, data_logca, data_logca2, data_vofla, data_sa, data_Sa, data_y, data_yCtry, data_c_barRefYear , header


# ======================================================================================================================================================================================================================
# Setting kids leisure: data and hypothesis
# ======================================================================================================================================================================================================================    

def set_ages(__growth_or_level, __header, __a_grid):
    AgestoAverage       = __a_grid[24:55]
    AgestoImpute        = __a_grid[0:20]
    ellMiddleAge        = pd.DataFrame(np.zeros((1,len(__header))), columns = __header)
    ellMiddleAgeZ       = pd.DataFrame(np.zeros(1), columns = ["ellMiddleAgeZ"]) if __growth_or_level == "level" else pd.DataFrame(np.zeros((1,len(__header))), columns = __header)
    return AgestoAverage, AgestoImpute, ellMiddleAge, ellMiddleAgeZ


def print_leisure_path(__KidsGetAdultLeisure):
    if __KidsGetAdultLeisure == 0: print("Path choosen: leisure from data.")
    if __KidsGetAdultLeisure == 1: print("Path choosen: kids leisure = 1.")
    if __KidsGetAdultLeisure == 2: print("Path choosen: kids leisure is adult average.")
    if __KidsGetAdultLeisure == 3: print("Path choosen: average weight leisure 0.5 * adult + 0.5 * kids (where kids = 1).")    

    
def kids_leisure_base_case(__header, __ellMiddleAge, __ellMiddleAgeZ):
    if len(__ellMiddleAgeZ.columns) == 1: __ellMiddleAgeZ["ellMiddleAgeZ"] = 1
    else:
        for i in __header: __ellMiddleAgeZ[i] = 1
    for i in __header: __ellMiddleAge[i] = 1
    return __ellMiddleAgeZ, __ellMiddleAge


def Kids_get_adult_average(__header, __data_saZ, __data_la, __data_la2, __data_laZ, __data_la2Z, __AgestoImpute, __AgestoAverage, __ellMiddleAge, __ellMiddleAgeZ):
    if (len(__ellMiddleAgeZ.columns)) == 1:
        __ellMiddleAgeZ["ellMiddleAgeZ"] = sum(__data_saZ["sa"][__AgestoAverage] * __data_laZ["la"][__AgestoAverage]) / sum(__data_saZ["sa"][__AgestoAverage])
        for i in __header:
            __ellMiddleAge[i]      = sum(__data_saZ["sa"][__AgestoAverage] * __data_la[i][__AgestoAverage]) / sum(__data_saZ["sa"][__AgestoAverage])
    else:
        for i in __header:
            __ellMiddleAgeZ[i] = sum(__data_saZ[i][__AgestoAverage] * __data_laZ[i][__AgestoAverage]) / sum(__data_saZ[i][__AgestoAverage])
        for i in __header:
            __ellMiddleAge[i]      = sum(__data_saZ[i][__AgestoAverage] * __data_la[i][__AgestoAverage]) / sum(__data_saZ[i][__AgestoAverage])
    return __ellMiddleAgeZ, __ellMiddleAge


def Kids_get_weighed_average_leisure(__header, __ellMiddleAge, __ellMiddleAgeZ, __data_la, __data_laZ,__data_saZ, __AgestoAverage):
    if len(__ellMiddleAgeZ.columns) == 1:
        __ellMiddleAgeZ["ellMiddleAgeZ"] = sum(__data_saZ["sa"][__AgestoAverage] * __data_laZ["la"][__AgestoAverage]) / sum(__data_saZ["sa"][__AgestoAverage])
        for i in __header: 
            __ellMiddleAge[i]         = sum(__data_saZ["sa"][__AgestoAverage] * __data_la[i][__AgestoAverage]) / sum(__data_saZ["sa"][__AgestoAverage])
    else:
        for i in __header:
            __ellMiddleAgeZ[i] = sum(__data_saZ[i][__AgestoAverage] * __data_laZ[i][__AgestoAverage]) / sum(__data_saZ[i][__AgestoAverage])
        for i in __header: 
            __ellMiddleAge[i]         = sum(__data_saZ[i][__AgestoAverage] * __data_la[i][__AgestoAverage]) / sum(__data_saZ[i][__AgestoAverage])
    __ellMiddleAge                    = (0.5*__ellMiddleAge) + (0.5*1)
    __ellMiddleAgeZ  = (0.5*__ellMiddleAgeZ) + (0.5*1)
    return __ellMiddleAgeZ, __ellMiddleAge


def apply_leisure_in_DataFrame(theta, ee, header, AgestoImpute, data_la, data_la2, data_laZ, data_la2Z, data_vofla, data_voflaZ, ellMiddleAge, ellMiddleAgeZ, KidsGetAdultLeisure):
    if KidsGetAdultLeisure == 1:
        for i in header:
            data_la.loc[AgestoImpute, i]  = 1
            data_la2.loc[AgestoImpute, i] = 1
            ell_i = float(ellMiddleAge[i].iloc[0])  # se ellMiddleAge[i] for Series de 1 elemento
            data_vofla.loc[AgestoImpute, i] = -(theta/ee) * (1 - ell_i)**ee
                            
            if len(ellMiddleAgeZ.columns) == 1:
                data_laZ.loc[AgestoImpute,  "la"]  = 1
                data_la2Z.loc[AgestoImpute, "la2"] = 1
                ell_z = float(ellMiddleAgeZ["ellMiddleAgeZ"].iloc[0])
                data_voflaZ.loc[AgestoImpute, "vofla"] = -(theta/ee) * (1 - ell_z)**ee            
            else:
                data_laZ.loc[AgestoImpute,  i] = 1
                data_la2Z.loc[AgestoImpute, i] = 1
                ell_i = float(ellMiddleAgeZ[i].iloc[0])
                data_voflaZ.loc[AgestoImpute, i] = -(theta/ee) * (1 - ell_i)**ee    

    if KidsGetAdultLeisure == 2 or KidsGetAdultLeisure == 3:
        
        for i in header:
            # extrai escalar corretamente (evita float(Series))
            ell_i = float(ellMiddleAge[i].iloc[0]) if hasattr(ellMiddleAge[i], "iloc") else float(ellMiddleAge[i])
            # SEM chained assignment
            data_la.loc[AgestoImpute,  i] = ell_i
            data_la2.loc[AgestoImpute, i] = ell_i**2
            data_vofla.loc[AgestoImpute, i] = -(theta/ee) * (1 - ell_i)**ee
            
            if len(ellMiddleAgeZ.columns) == 1:
                colZ = ellMiddleAgeZ.columns[0]
                ell_z = float(ellMiddleAgeZ[colZ].iloc[0])
                data_laZ.loc[AgestoImpute,  "la"] = ell_z
                data_la2Z.loc[AgestoImpute, "la2"] = ell_z**2
                data_voflaZ.loc[AgestoImpute, "vofla"] = -(theta/ee) * (1 - ell_z)**ee
            else:
                ell_zi = float(ellMiddleAgeZ[i].iloc[0]) if hasattr(ellMiddleAgeZ[i], "iloc") else float(ellMiddleAgeZ[i])
                data_laZ.loc[AgestoImpute,  i] = ell_zi
                data_la2Z.loc[AgestoImpute, i] = ell_zi**2
                data_voflaZ.loc[AgestoImpute, i] = -(theta/ee) * (1 - ell_zi)**ee

    return data_la, data_laZ, data_la2, data_la2Z, data_vofla, data_voflaZ
                

def set_Kids_Leisure(KidsGetAdultLeisure, theta, ee, header, data_saZ, a_grid, data_la, data_la2, data_laZ, data_la2Z, data_vofla, data_voflaZ):
    print_leisure_path(KidsGetAdultLeisure)
    if len(data_laZ.columns) !=  1: growth_or_level = "growth"
    else: growth_or_level = "level"
    AgestoAverage, AgestoImpute, ellMiddleAge, ellMiddleAgeZ = set_ages(growth_or_level, header, a_grid)    
    if int(KidsGetAdultLeisure) == 1:     ellMiddleAgeZ, ellMiddleAge = kids_leisure_base_case(header, ellMiddleAge, ellMiddleAgeZ)
    if int(KidsGetAdultLeisure) == 2:     ellMiddleAgeZ, ellMiddleAge = Kids_get_adult_average(header, data_saZ, data_la, data_la2, data_laZ, data_la2Z, AgestoImpute, AgestoAverage, ellMiddleAge, ellMiddleAgeZ)
    if int(KidsGetAdultLeisure) == 3:     ellMiddleAgeZ, ellMiddleAge = Kids_get_weighed_average_leisure(header, ellMiddleAge, ellMiddleAgeZ, data_la, data_laZ, data_saZ, AgestoAverage)
    data_la, data_laZ, data_la2, data_la2Z, data_vofla, data_voflaZ = apply_leisure_in_DataFrame(theta, ee, header, AgestoImpute, data_la, data_la2, data_laZ, data_la2Z, data_vofla, data_voflaZ, ellMiddleAge, ellMiddleAgeZ, KidsGetAdultLeisure)
    return data_la, data_laZ, data_la2, data_la2Z, data_vofla, data_voflaZ


# ======================================================================================================================================================================================================================
# Equation (4): Flow utility & lifetime utility
# ======================================================================================================================================================================================================================

def set_vector(__growth_or_level, __header, __StateMain, __a_grid):
    u_flow = pd.DataFrame(np.zeros((len(__a_grid),len(__header))) , columns = __header)
    u_flowZ = pd.DataFrame(np.zeros((len(__a_grid),1 if __growth_or_level == "level" else len(__header))), columns = [__StateMain[1]] if __growth_or_level == "level" else __header)
    u_flow.index = np.arange(1,len(__a_grid)+1)
    u_flowZ.index = np.arange(1,len(__a_grid)+1)
    return u_flow, u_flowZ


def set_u_flow(__silent_mode, __header, __StateMain, __a_grid, __u_bar, __data_logca, __data_vofla, __data_logcaZ, __data_voflaZ, u_barZ):
   
    if len(__data_logcaZ.columns) != 1: growth_or_level = "growth"
    
    else: growth_or_level = "level"
    u_flow, u_flowZ     = set_vector(growth_or_level, __header, __StateMain, __a_grid)
    
    for i in __header:
        u_flow[i] = u_barZ + __data_logca[i] + __data_vofla[i]
    if growth_or_level == "level":  u_flowZ[__StateMain[1]] =  __u_bar["u_bar"][np.where(__u_bar["uf"] == __StateMain[1])[0][0]] + __data_logcaZ["logca"] + __data_voflaZ["vofla"]
    else:
        for i in __header: 
            u_flowZ[i] =  u_barZ + __data_logcaZ[i] + __data_voflaZ[i]
    if __silent_mode == "off": print("Current u_bar used to compute u_flow and u_flowZ is equal to ",u_barZ )
    
    u_flowZ.columns = ["35"]   # ou ["SP"]
    
    return u_flow, u_flowZ


# ======================================================================================================================================================================================================================
# Average over ages, weighting by survival rates in reference country
# Note: data that has been aggregated - so e^(ga) does NOT appear.
# ======================================================================================================================================================================================================================

def compute_expected_values(__header, __theta, __ee, __data_saZ, __data_ca, __data_la, __data_logca, __data_vofla, __data_la2, __data_logca2):
    c_bar, l_bar, Elogc, Evofl, vofl_bar, Eell2, Elogc2 = set_object(1, __header), set_object(1, __header), set_object(1, __header), set_object(1,__header), set_object(1, __header), set_object(1, __header), set_object(1, __header)
    for i in __header:
        c_bar[i]     = sum(__data_saZ["sa" if len(__data_saZ.columns) == 1 else i] * __data_ca[i])        # Equation (15)
        l_bar[i]     = sum(__data_saZ["sa" if len(__data_saZ.columns) == 1 else i] * __data_la[i])        # Equation (16)
        Elogc[i]     = sum(__data_saZ["sa" if len(__data_saZ.columns) == 1 else i] * __data_logca[i])     # Equation (17)
        Evofl[i]     = sum(__data_saZ["sa" if len(__data_saZ.columns) == 1 else i] * __data_vofla[i])     # Equation (18)
        Eell2[i]     = sum(__data_saZ["sa" if len(__data_saZ.columns) == 1 else i] * __data_la2[i])       # pending
        Elogc2[i]    = sum(__data_saZ["sa" if len(__data_saZ.columns) == 1 else i] * __data_logca2[i])    # pending
        vofl_bar[i]  = -(__theta/__ee)*((1-l_bar[i])**__ee)        # last term equation (19)
    return c_bar, l_bar, Elogc, Evofl, vofl_bar, Eell2, Elogc2


def compute_expected_valuesZ(__header, __theta, __ee, __data_saZ, __data_caZ, __data_laZ, __data_logcaZ, __data_voflaZ, __data_la2Z, __data_logca2Z):
    c_barZ, l_barZ, ElogcZ, EvoflZ, Eell2Z, Elogc2Z, vofl_barZ = set_object(1, ["c_barZ"] if len(__data_saZ.columns) == 1 else __header), set_object(1, ["l_barZ"] if len(__data_saZ.columns) == 1 else __header), set_object(1, ["ElogcZ"] if len(__data_saZ.columns) == 1 else __header), set_object(1, ["EvoflZ"] if len(__data_saZ.columns) == 1 else __header), set_object(1, ["Eell2Z"]  if len(__data_saZ.columns) == 1 else __header), set_object(1, ["Elogc2Z"] if len(__data_saZ.columns) == 1 else __header), set_object(1, ["vofl_barZ"]  if len(__data_saZ.columns) == 1 else __header)
    if len(__data_saZ.columns) == 1:
        c_barZ["c_barZ"]        = sum(__data_saZ["sa"] * __data_caZ["ca"])          # eq.(15)
        l_barZ["l_barZ"]        = sum(__data_saZ["sa"] * __data_laZ["la"])          # eq.(16)
        ElogcZ["ElogcZ"]        = sum(__data_saZ["sa"] * __data_logcaZ["logca"])    # eq.(17)
        EvoflZ["EvoflZ"]        = sum(__data_saZ["sa"] * __data_voflaZ["vofla"])    # eq.(18)
        Eell2Z["Eell2Z"]        = sum(__data_saZ["sa"] * __data_la2Z["la2"])        # used for std. dev.
        Elogc2Z["Elogc2Z"]      = sum(__data_saZ["sa"] * __data_logca2Z["logca2"])  # used for std. dev.
        vofl_barZ["vofl_barZ"]  = -(__theta/__ee)*((1-l_barZ)**__ee)                # last term equation (19)
    else:
        for i in __header:
            c_barZ[i]        = sum(__data_saZ[i] * __data_caZ[i])          # eq.(15)
            l_barZ[i]        = sum(__data_saZ[i] * __data_laZ[i])          # eq.(16)
            ElogcZ[i]        = sum(__data_saZ[i] * __data_logcaZ[i])    # eq.(17)
            EvoflZ[i]        = sum(__data_saZ[i] * __data_voflaZ[i])    # eq.(18)
            Eell2Z[i]        = sum(__data_saZ[i] * __data_la2Z[i])        # used for std. dev.
            Elogc2Z[i]      = sum(__data_saZ[i] * __data_logca2Z[i])  # used for std. dev.
            vofl_barZ[i]  = -(__theta/__ee)*((1-l_barZ[i])**__ee)               # last term equation (19)
    return c_barZ, l_barZ, ElogcZ, EvoflZ, Eell2Z, Elogc2Z, vofl_barZ
 
   
# ======================================================================================================================================================================================================================
# KeyFacts: c_bar, l_bar, std_logc, std_ell, life_exp & cons. ratio (cy)
# Average over ages, weighting by survival rates in reference country
# Note: data that has been aggregated - so e^(ga) does NOT appear.
# ======================================================================================================================================================================================================================
def compute_KeyFacts(header, c_bar, data_c_barRefYear, data_yCtry, Elogc2, Elogc, Eell2, l_bar, data_Sa):
    """
    Retorna:
      - cyraw[i]     = (c_bar[i] * c_barRefYear[i]) / yCtry[i]
      - std_logc[i]  = sqrt(Elogc2[i] - (Elogc[i]^2))
      - std_ell[i]   = sqrt(Eell2[i]  - (l_bar[i]^2))
      - life_exp[i]  = sum(Sa[i])
    Faz extração segura de escalares quando os inputs forem Series/DataFrame com 1 elemento.
    """

    def _scalar(x):
        """Converte x em escalar float quando x for Series/DataFrame/array/list com 1 elemento."""
        if isinstance(x, pd.DataFrame):
            # pega primeiro elemento (assumindo 1x1 ou pelo menos algo que faça sentido)
            return float(x.iloc[0, 0])
        if isinstance(x, pd.Series):
            return float(x.iloc[0]) if len(x) > 0 else float("nan")
        if isinstance(x, (np.ndarray, list, tuple)):
            arr = np.asarray(x)
            return float(arr.ravel()[0]) if arr.size > 0 else float("nan")
        # já é escalar
        return float(x)

    def _get(obj, key):
        """
        Pega obj[key] e converte para escalar quando necessário.
        Funciona para dict/Series/DataFrame (coluna), listas etc.
        """
        try:
            val = obj[key]
        except Exception:
            # fallback: às vezes key pode ser string vs int etc.
            val = obj[str(key)] if hasattr(obj, "__getitem__") else obj
        return _scalar(val)

    cyraw     = set_object(1, header)
    std_logc  = set_object(1, header)
    std_ell   = set_object(1, header)
    life_exp  = set_object(1, header)

    for i in header:
        # cyraw
        cbar_i   = _get(c_bar, i)
        cref_i   = _get(data_c_barRefYear, i)
        y_i      = _get(data_yCtry, i)
        cyraw[i] = (cbar_i * cref_i) / y_i

        # std_logc
        elogc2_i = _get(Elogc2, i)
        elogc_i  = _get(Elogc, i)
        var_c    = elogc2_i - (elogc_i ** 2)
        std_logc[i] = math.sqrt(var_c) if var_c >= 0 else float("nan")

        # std_ell
        ell2_i   = _get(Eell2, i)
        lbar_i   = _get(l_bar, i)
        var_l    = ell2_i - (lbar_i ** 2)
        std_ell[i] = math.sqrt(var_l) if var_l >= 0 else float("nan")

        # life expectancy (soma do vetor Sa)
        sa_i = data_Sa[i]
        if isinstance(sa_i, (pd.Series, pd.DataFrame)):
            life_exp[i] = float(np.nansum(sa_i.to_numpy()))
        else:
            life_exp[i] = float(np.nansum(sa_i))

    return cyraw, std_logc, std_ell, life_exp


def compute_KeyFactsZ(header, c_barZ, data_c_bar_RefYearZ, data_yZ, Elogc2Z, ElogcZ, Eell2Z, l_barZ, data_SaZ):

    def _scalar(x):
        """Converte x em escalar float quando x for Series/DataFrame/array/list com 1 elemento."""
        if isinstance(x, pd.DataFrame):
            return float(x.iloc[0, 0])
        if isinstance(x, pd.Series):
            return float(x.iloc[0]) if len(x) > 0 else float("nan")
        if isinstance(x, (np.ndarray, list, tuple)):
            arr = np.asarray(x)
            return float(arr.ravel()[0]) if arr.size > 0 else float("nan")
        return float(x)

    def _get(obj, key):
        """Pega obj[key] e devolve escalar float quando necessário."""
        val = obj[key]
        return _scalar(val)

    one_col = (hasattr(c_barZ, "columns") and len(c_barZ.columns) == 1)

    keys = (["cyrawZ"] if one_col else header)
    cyrawZ     = set_object(1, keys)
    std_logcZ  = set_object(1, (["std_logcZ"] if one_col else header))
    std_ellZ   = set_object(1, (["std_ellZ"]  if one_col else header))
    life_expZ  = set_object(1, (["life_expZ"] if one_col else header))

    if one_col:
        # nomes das colunas (pegamos genericamente para não depender de nomes fixos)
        col_c   = c_barZ.columns[0]
        col_e2  = Elogc2Z.columns[0]
        col_e   = ElogcZ.columns[0]
        col_l2  = Eell2Z.columns[0]
        col_lb  = l_barZ.columns[0]
        col_sa  = data_SaZ.columns[0] if hasattr(data_SaZ, "columns") else "Sa"

        # extrair escalares
        cbar   = _scalar(c_barZ[col_c])
        cref   = _scalar(data_c_bar_RefYearZ)
        yval   = _scalar(data_yZ)

        elogc2 = _scalar(Elogc2Z[col_e2])
        elogc  = _scalar(ElogcZ[col_e])
        ell2   = _scalar(Eell2Z[col_l2])
        lbar   = _scalar(l_barZ[col_lb])

        # cálculos
        cyrawZ["cyrawZ"] = (cbar * cref) / yval

        var_c = elogc2 - (elogc ** 2)
        std_logcZ["std_logcZ"] = math.sqrt(var_c) if var_c >= 0 else float("nan")

        var_l = ell2 - (lbar ** 2)
        std_ellZ["std_ellZ"] = math.sqrt(var_l) if var_l >= 0 else float("nan")

        # life_exp: soma do vetor Sa (se for coluna com 100 linhas, soma dá um escalar)
        sa_vec = data_SaZ[col_sa] if hasattr(data_SaZ, "columns") else data_SaZ
        if isinstance(sa_vec, (pd.Series, pd.DataFrame)):
            life_expZ["life_expZ"] = float(np.nansum(sa_vec.to_numpy()))
        else:
            life_expZ["life_expZ"] = float(np.nansum(sa_vec))

    else:
        for i in header:
            # cyraw
            cyrawZ[i] = (_get(c_barZ, i) * _get(data_c_bar_RefYearZ, i)) / _get(data_yZ, i)

            # std_logc
            var_c = _get(Elogc2Z, i) - (_get(ElogcZ, i) ** 2)
            std_logcZ[i] = math.sqrt(var_c) if var_c >= 0 else float("nan")

            # std_ell
            var_l = _get(Eell2Z, i) - (_get(l_barZ, i) ** 2)
            std_ellZ[i] = math.sqrt(var_l) if var_l >= 0 else float("nan")

            # life_exp
            sa_i = data_SaZ[i]
            if isinstance(sa_i, (pd.Series, pd.DataFrame)):
                life_expZ[i] = float(np.nansum(sa_i.to_numpy()))
            else:
                life_expZ[i] = float(np.nansum(sa_i))

    return cyrawZ, std_logcZ, std_ellZ, life_expZ


def set_KeyFacts_vector(header, c_bar, l_bar, std_logc, std_ell, life_exp, cyraw):

    line_names = ["c_bar", "l_bar", "std_logc", "std_ell", "life_exp", "cyraw"]

    KeyFacts = pd.DataFrame(
        np.zeros((6, len(header))),
        index=line_names,
        columns=header
    )

    def _scalar(x):
        if isinstance(x, pd.Series):
            return float(x.iloc[0])
        return float(x)

    for i in header:
        KeyFacts.loc["c_bar",     i] = _scalar(c_bar[i])
        KeyFacts.loc["l_bar",     i] = _scalar(l_bar[i])
        KeyFacts.loc["std_logc",  i] = _scalar(std_logc[i])
        KeyFacts.loc["std_ell",   i] = _scalar(std_ell[i])
        KeyFacts.loc["life_exp",  i] = _scalar(life_exp[i])
        KeyFacts.loc["cyraw",     i] = _scalar(cyraw[i])

    return KeyFacts.T


# ======================================================================================================================================================================================================================
#  Equation (12)
# ======================================================================================================================================================================================================================
def build_numerator_equation_12_partI(header, a_grid, betaToTheA, data_Sa, data_SaZ):

    # DataFrame de saída
    DeltaSa = set_object(len(a_grid), header)
    DeltaSa.index = np.arange(1, len(a_grid) + 1)

    # beta^a
    betatothea = pd.DataFrame(betaToTheA, columns=["beta^a"])
    betatothea.index = np.arange(1, len(a_grid) + 1)

    one_col_Z = (hasattr(data_SaZ, "columns") and len(data_SaZ.columns) == 1)

    for i in header:

        # seleciona SaZ correto
        SaZ_i = data_SaZ["Sa"] if one_col_Z else data_SaZ[i]

        # denominador (escalar, calculado uma vez por UF)
        denom = float((betaToTheA * SaZ_i).sum())

        for a in a_grid:
            beta_a = float(betatothea.loc[a, "beta^a"])
            Sa_a   = float(data_Sa.loc[a, i])
            SaZ_a  = float(SaZ_i.loc[a])

            DeltaSa.loc[a, i] = beta_a * (Sa_a - SaZ_a) / denom

    return DeltaSa, betatothea


def build_denominator_equation_12_partII(T, header, StateMain, betatothea, u_flow, u_flowZ, data_Sa, data_SaZ, neg_util):
    # objetos de saída
    Vmain = pd.DataFrame(0.0, index=[0], columns=header)
    log_lambda_Quick = pd.DataFrame(0.0, index=[0], columns=header)

    # Vref depende de T
    if T == 1:
        Vref = pd.DataFrame(0.0, index=[0], columns=["Vref"])
        state_ref = str(StateMain[2])
    else:
        Vref = pd.DataFrame(0.0, index=[0], columns=header)

    beta = betatothea["beta^a"]

    # Vmain e flag de utilidade negativa
    for i in header:
        vmain_i = (beta * u_flow[i] * data_Sa[i]).sum()
        Vmain.loc[0, i] = vmain_i
        neg_util.loc["Vmain", i] = 1 if vmain_i < 0 else 0

    # Vref
    if T == 1:
        Vref.loc[0, "Vref"] = (beta * u_flowZ[state_ref] * data_SaZ["Sa"]).sum()
    else:
        for i in header:
            Vref.loc[0, i] = (beta * u_flowZ[i] * data_SaZ[i]).sum()

    # log_lambda_Quick
    for i in header:
        denom = (beta * data_SaZ["Sa" if T == 1 else i]).sum()
        ref_val = Vref.loc[0, "Vref"] if T == 1 else Vref.loc[0, i]
        log_lambda_Quick.loc[0, i] = (1 / T) * (Vmain.loc[0, i] - ref_val) / denom

    return Vmain, Vref, neg_util, log_lambda_Quick


def compute_Uprime40(__header, __data_ca, __g):
    Age40 = 40
    c40, uprime40 = set_object(1, __header), set_object(1, __header)
    for i in __header:
        c40[i]      = __data_ca[i][Age40] * math.exp(-__g * 40)
        uprime40[i] = 1 / c40[i]
    return Age40, uprime40


def compute_SurvivalRate40(a_grid, Age40, header, data_Sa):
    Sa40 = pd.DataFrame(
        np.zeros((len(a_grid) + 1 - Age40, len(header))),
        columns=header
    )
    Sa40.index = np.arange(Age40, len(a_grid) + 1)

    for i in header:
        denom = data_Sa.loc[Age40, i]
        for a in Sa40.index:
            Sa40.loc[a, i] = data_Sa.loc[a, i] / denom  # Sa(40)=1

    return Sa40

    
def compute_beta40(a_grid, Age40, header, betatothea):
    beta40 = pd.DataFrame(
        np.zeros((len(a_grid) + 1 - Age40, len(header))),
        columns=header
    )
    beta40.index = np.arange(Age40, len(a_grid) + 1)

    denom = betatothea.loc[Age40, "beta^a"]

    for i in header:
        for a in beta40.index:
            beta40.loc[a, i] = betatothea.loc[a, "beta^a"] / denom

    return beta40


def compute_uflow40(a_grid, header, g, u_flow):
    u_flow40 = set_object(len(a_grid), header)
    u_flow40.index = np.arange(1, len(a_grid) + 1)

    for i in header:
        for a in u_flow40.index:
            u_flow40.loc[a, i] = u_flow.loc[a, i] - (g * 40)

    return u_flow40


def compute_V40_and_Value_of_Life(__Age40, __MaxAge, __header, __beta40, __data_c_bar_RefYearZ, __u_flow40, __uprime40, __Sa40):
    V40 =  set_object(1, __header)
    ValueofLife = pd.DataFrame(np.zeros((1, len(__header))), columns = __header)
    for i in __header:
        V40[i] = sum(__beta40[i] * __u_flow40[i][__Age40-1: __MaxAge] * __Sa40[i])    
        ValueofLife[i] = V40[i] / __uprime40[i] * (__data_c_bar_RefYearZ  if isinstance(__data_c_bar_RefYearZ, float) else __data_c_bar_RefYearZ[i])# where I was supposed to use this?
    return V40, ValueofLife


def compute_y_tilde_and_log_y_tilde(header, data_y, data_yZ):
    y_tilde     = set_object(1, header)
    log_y_tilde = set_object(1, header)

    for i in header:
        num = data_y[i].iloc[0]
        denom_val = data_yZ if isinstance(data_yZ, (int, float)) else data_yZ[i].iloc[0]

        y_val = num / denom_val

        y_tilde.loc[0, i]     = y_val
        log_y_tilde.loc[0, i] = math.log(y_val)

    return y_tilde, log_y_tilde


# ======================================================================================================================================================================================================================
# Equation (19) - all 5 terms below are computed here.
# Life Expectancy
# Consumption Share (C/Y)
# Leisure
# Cons. Inequality
# Leisure Inequality
# ======================================================================================================================================================================================================================

def compute_eq19_LifeExpectancy(__header, __DeltaSa, __u_flow):
    termLE  = set_object(1, __header)
    for i in __header:
        termLE[i] = sum(__DeltaSa[i] * __u_flow[i])
    return termLE


def compute_eq19_ShareConsumption(header, c_bar, c_barZ, y_tilde):
    termC  = set_object(1, header)
    termCY = set_object(1, header)

    for i in header:
        cbar_i = c_bar[i].iloc[0]

        cbarZ_i = (
            c_barZ["c_barZ"].iloc[0]
            if len(c_barZ.columns) == 1
            else c_barZ[i].iloc[0]
        )

        ytilde_i = y_tilde[i].iloc[0]

        termC.loc[0, i]  = math.log(cbar_i) - math.log(cbarZ_i)
        termCY.loc[0, i] = termC.loc[0, i] - math.log(ytilde_i)

    return termC, termCY


def compute_eq19_Leisure(__header, __vofl_bar, __vofl_barZ):
    terml   = set_object(1, __header)
    for i in __header:
        terml[i] = __vofl_bar[i] - (__vofl_barZ["vofl_barZ"] if len(__vofl_barZ.columns) == 1 else __vofl_barZ[i])
    return terml


def compute_eq19_ConsumptionInequality(header, Elogc, c_bar, ElogcZ, c_barZ):
    termC_ineq = set_object(1, header)

    for i in header:
        elogc_i = Elogc[i].iloc[0]
        cbar_i  = c_bar[i].iloc[0]

        elogcZ_i = (
            ElogcZ["ElogcZ"].iloc[0]
            if len(ElogcZ.columns) == 1
            else ElogcZ[i].iloc[0]
        )

        cbarZ_i = (
            c_barZ["c_barZ"].iloc[0]
            if len(c_barZ.columns) == 1
            else c_barZ[i].iloc[0]
        )

        termC_ineq.loc[0, i] = (
            elogc_i
            - math.log(cbar_i)
            - (elogcZ_i - math.log(cbarZ_i))
        )

    return termC_ineq


def compute_eq19_LeisureInequality(__header, __Evofl, __vofl_bar, __EvoflZ, __vofl_barZ):
    terml_ineq  = set_object(1, __header)
    for i in __header:
        terml_ineq[i]  = (__Evofl[i] - __vofl_bar[i]) - ((__EvoflZ["EvoflZ"] if len(__EvoflZ.columns) == 1 else __EvoflZ[i]) - (__vofl_barZ["vofl_barZ"] if len(__vofl_barZ.columns) == 1 else __vofl_barZ[i]))
    return terml_ineq

# checking if downloanding year accordingly
# mainmoments["35"]["ca"]
# mainmomentsZ["35"]["ca"]

# y[y["cod_uf"]==35]
# yZ[yZ["cod_uf"]==35]
# y[y["cod_uf"]==35]["pib_pc"]/yZ[yZ["cod_uf"]==35]["pib_pc"] <= y_tilde 

# ======================================================================================================================================================================================================================
# Main function
# ======================================================================================================================================================================================================================

def lambdastats_level(silent_mode, year, StateMain, KidsGetAdultLeisure, HHSizeEquivScale, share_type, JKParameters):
     
    uf                                                                              = set_uf(year)
    mainmoments                                                                     = set_main_moment_dic_from_folder(year)
    mainmomentsZ                                                                    = set_main_moment_dic_from_folder(2002)
    
    # corrigind o indice de 2002
    for k, df in mainmomentsZ.items(): mainmomentsZ[k] = df.set_index("age", drop=False)
    
    a_grid,beta, betaToTheA, epsilon, ee, g,MaxAge, StartAge, theta, ValueofLife    = define_parameters(uf, JKParameters)
    
    y, C, G, c_barRefYear, u_bar                                                    = set_agregate_and_bar_variables(silent_mode, year, uf, StateMain, mainmoments, share_type, JKParameters)
    yZ, CZ, GZ, c_barRefYearZ, u_barZ                                               = set_agregate_and_bar_variables(silent_mode, 2002, uf, ["São Paulo", "SP", 35, 2002, 1], mainmomentsZ, share_type, JKParameters)
    T                                                                               = 1    

    for i in mainmoments: mainmoments[i].index = np.arange(1,len(a_grid)+1)

    # ==================================================================================================================================================================================================================
    data_ref, data_caZ, data_logcaZ, data_logca2Z, data_laZ, data_la2Z, data_voflaZ, data_saZ, data_SaZ, data_yZ, data_c_bar_RefYearZ = set_data_of_reference(mainmomentsZ, ["São Paulo", "SP", 35, 2002, 1], yZ, c_barRefYearZ)

    # ==================================================================================================================================================================================================================
    data_ca, data_la, data_la2, data_logca, data_logca2, data_vofla, data_sa, data_Sa, data_y, data_yCtry, data_c_barRefYear, header = set_data_for_main_states(StateMain, mainmoments, y, data_c_bar_RefYearZ)

    # ==================================================================================================================================================================================================================
    data_la, data_laZ, data_la2, data_la2Z, data_vofla, data_voflaZ = set_Kids_Leisure(KidsGetAdultLeisure, theta, ee, header, data_saZ, a_grid, data_la, data_la2, data_laZ, data_la2Z, data_vofla, data_voflaZ)


    # ==================================================================================================================================================================================================================
    u_barZ_2002 = u_barZ[u_barZ["uf"]=="SP"]["u_bar"].iloc[0]
    u_flow, u_flowZ = set_u_flow(silent_mode, header, StateMain, a_grid, u_bar, data_logca, data_vofla, data_logcaZ, data_voflaZ, u_barZ_2002)


    # ==================================================================================================================================================================================================================
    neg_util = compute_negative_utility(header, a_grid, u_flow)


    # ==================================================================================================================================================================================================================
    ## if silent_mode == "off": print_summary_table(data_la, data_laZ, data_la2, data_la2Z, data_vofla, data_voflaZ, u_flow, u_flowZ, a_grid, StateMain, uf)


    # ==================================================================================================================================================================================================================
    # Average over ages, weighting by survival rates in reference country
    # Note: data that has been aggregated - so e^(ga) does NOT appear.
    # ==================================================================================================================================================================================================================
    c_bar, l_bar, Elogc, Evofl, vofl_bar, Eell2, Elogc2 = compute_expected_values(header, theta, ee, data_saZ, data_ca, data_la, data_logca, data_vofla, data_la2, data_logca2)
    c_barZ, l_barZ, ElogcZ, EvoflZ, Eell2Z, Elogc2Z, vofl_barZ = compute_expected_valuesZ(header, theta, ee, data_saZ, data_caZ, data_laZ, data_logcaZ, data_voflaZ, data_la2Z, data_logca2Z)

    # ==================================================================================================================================================================================================================
    #   KeyFacts: c_bar, l_bar, std_logc, std_ell, life_exp & cons. ratio (cy)
    # ==================================================================================================================================================================================================================
    
    # sanity check using the same c_BarREf
    # print(data_c_barRefYear)
    # print(data_c_bar_RefYearZ)
    
    cyraw, std_logc, std_ell,life_exp = compute_KeyFacts(header, c_bar, data_c_barRefYear, data_yCtry, Elogc2, Elogc, Eell2,l_bar, data_Sa) 
    cyrawZ, std_logcZ, std_ellZ, life_expZ = compute_KeyFactsZ(header, c_barZ, data_c_bar_RefYearZ, data_yZ, Elogc2Z, ElogcZ, Eell2Z, l_barZ, data_SaZ)
    KeyFacts = set_KeyFacts_vector(header, c_bar, l_bar, std_logc, std_ell, life_exp, cyraw)

    # ==================================================================================================================================================================================================================
    #  Equation (12)
    # ==================================================================================================================================================================================================================
    DeltaSa, betatothea = build_numerator_equation_12_partI(header, a_grid, betaToTheA, data_Sa, data_SaZ)
    Vmain, Vref, neg_util, log_lambda_Quick = build_denominator_equation_12_partII(T, header, ["São Paulo", "SP", 35, 2002, 1], betatothea, u_flow, u_flowZ, data_Sa, data_SaZ, neg_util)
    Age40, uprime40         = compute_Uprime40(header, data_ca, g)
    Sa40                    = compute_SurvivalRate40(a_grid, Age40, header, data_Sa) 
    beta40                  = compute_beta40(a_grid, Age40, header, betatothea)
    u_flow40                = compute_uflow40(a_grid, header, g, u_flow)
    V40, ValueofLife        = compute_V40_and_Value_of_Life(Age40, MaxAge, header, beta40, data_c_bar_RefYearZ, u_flow40, uprime40, Sa40)
    print("-")
    print(data_y["35"])
    print("-")
    print(data_yZ)
    
    y_tilde, log_y_tilde    = compute_y_tilde_and_log_y_tilde(header, data_y, data_yZ)

    # ==================================================================================================================================================================================================================
    # Equation (19) - all 5 terms below are computed here.
    # Life Expectancy
    # Consumption Share (C/Y)
    # Leisure
    # Cons. Inequality
    # Leisure Inequality
    # ==================================================================================================================================================================================================================
    termLE          = compute_eq19_LifeExpectancy(header, DeltaSa, u_flow)
    termC, termCY   = compute_eq19_ShareConsumption(header, c_bar, c_barZ, y_tilde)
    terml = compute_eq19_Leisure(header, vofl_bar, vofl_barZ)
    termC_ineq = compute_eq19_ConsumptionInequality(header, Elogc, c_bar, ElogcZ, c_barZ)
    terml_ineq = compute_eq19_LeisureInequality(header, Evofl, vofl_bar, EvoflZ, vofl_barZ)
    
    log_lambda = pd.DataFrame(np.zeros((1, len(header))), columns = header)
    for i in header:  log_lambda[i]  = termLE[i] + termC[i] + terml[i] + termC_ineq[i] + terml_ineq[i]

    lambd       = pd.DataFrame(np.zeros((1, len(header))), columns = header)

    for i in header: lambd.loc[0, i] = math.exp(log_lambda[i].iloc[0])


    # ==================================================================================================================================================================================================================
    # Results vector - between countries OR growth rates
    # ==================================================================================================================================================================================================================
    results = build_results(header, T, KeyFacts, lambd, y_tilde, log_lambda, log_y_tilde, termLE, termCY, terml, termC_ineq, terml_ineq)
    
    cols_obj = results.select_dtypes(include="object").columns
   
    results[cols_obj] = results[cols_obj].apply(lambda col: pd.to_numeric(col, errors="coerce"))
    results= results.reset_index(drop= False)


    # dicionário IBGE -> sigla
    map_uf_sigla = {
        11: "RO", 12: "AC", 13: "AM", 14: "RR", 15: "PA", 16: "AP", 17: "TO",
        21: "MA", 22: "PI", 23: "CE", 24: "RN", 25: "PB", 26: "PE", 27: "AL",
        28: "SE", 29: "BA",
        31: "MG", 32: "ES", 33: "RJ", 35: "SP",
        41: "PR", 42: "SC", 43: "RS",
        50: "MS", 51: "MT", 52: "GO", 53: "DF"
    }
    

    # trazer o índice para coluna
    results = results.reset_index().rename(columns={"index": "cod_uf"})
    
    # criar a sigla
    results["uf_sigla"] = results["cod_uf"].astype(int).map(map_uf_sigla)
    
    # reorganizar colunas (cod_uf e uf_sigla no começo)
    cols = ["cod_uf", "uf_sigla"] + [c for c in results.columns if c not in ["cod_uf", "uf_sigla"]]
    results = results[cols]

    return results, KeyFacts, log_lambda, y


# ======================================================================================================================================================================================================================
# Main Code
# ======================================================================================================================================================================================================================

# sys.exit("Código Validado")

# ======================================================================================================================================================================================================================
# Year = 2017
# ======================================================================================================================================================================================================================
silent_mode= "on"
year= 2017
JKParameters  = "Brasil"
StateMain= ["São Paulo", "SP", 35, 2017, 1] # acho que nessa data consigo ancorar em 2002
share_type= "consump_share_full_income"
KidsGetAdultLeisure= 1 # kids get adult leisure
HHSizeEquivScale= 1

results17, KeyFacts17, log_lambda17, y17 = lambdastats_level(silent_mode, year, StateMain, KidsGetAdultLeisure, HHSizeEquivScale, share_type, JKParameters)
results17= results17.drop(["level_0"], axis= "columns")
del silent_mode, JKParameters, StateMain, share_type, KidsGetAdultLeisure, HHSizeEquivScale



# ======================================================================================================================================================================================================================
# Year = 2002
# ======================================================================================================================================================================================================================

silent_mode= "off"
year= 2002
JKParameters  = "Brasil"
StateMain= ["São Paulo", "SP", 35, 2002, 1]
share_type= "consump_share_full_income"
KidsGetAdultLeisure= 1 # kids get adult leisure
HHSizeEquivScale= 1


results02, KeyFacts02, log_lambda02, y02 = lambdastats_level(silent_mode, year, StateMain, KidsGetAdultLeisure, HHSizeEquivScale, share_type, JKParameters)
results02= results02.drop(["level_0"], axis= "columns")
del silent_mode, JKParameters, StateMain, share_type, KidsGetAdultLeisure, HHSizeEquivScale


# ======================================================================================================================================================================================================================
# Year = 2008
# ======================================================================================================================================================================================================================
silent_mode= "off"
year= 2008
JKParameters  = "Brasil"
StateMain= ["São Paulo", "SP", 35, 2008, 1] # acho que nessa data consigo ancorar em 2002
share_type= "consump_share_full_income"
KidsGetAdultLeisure= 1 # kids get adult leisure
HHSizeEquivScale= 1


results08, KeyFacts08, log_lambda08, y08 = lambdastats_level(silent_mode, year, StateMain, KidsGetAdultLeisure, HHSizeEquivScale, share_type, JKParameters)
results08= results08.drop(["level_0"], axis= "columns")
del silent_mode, JKParameters, StateMain, share_type, KidsGetAdultLeisure, HHSizeEquivScale


# ======================================================================================================================================================================================================================
# set panel
# ======================================================================================================================================================================================================================

del year

####################
# set 2002 data
####################
results02.insert(0, "year", 2002)
KeyFacts02= KeyFacts02.reset_index(drop= False).rename(columns= {"index":"cod_uf"})
log_lambda02= log_lambda02.T.reset_index(drop= False).rename(columns= {"index":"cod_uf", 0:"log_lambda"})
ipea02= pd.read_excel('/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/input/ipea/2002/dados_ipea_2002.xlsx').drop(["uf_name", "year"], axis= "columns").rename(columns= {"uf_code":"cod_uf"})
ipea02['cod_uf'] = ipea02['cod_uf'].astype('str')
dt_share= pd.read_csv(f"/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/output/dados_processados/2002/main_moments/data_share.csv", sep=";", decimal= ",").rename(columns= {"uf":"cod_uf"})
dt_share["cod_uf"]= dt_share["cod_uf"].astype(str)
y02["cod_uf"]= y02["cod_uf"].astype(str)
from functools import reduce

dfs = [results02, log_lambda02, KeyFacts02, ipea02, dt_share, y02.drop("uf", axis= "columns")]
result_panel_2002 = reduce(lambda left, right: left.merge(right, how='left', on='cod_uf'), dfs)


del results02, KeyFacts02, log_lambda02, ipea02, dt_share, y02, dfs


####################
# set 2008 data
####################
results08.insert(0, "year", 2008)
KeyFacts08= KeyFacts08.reset_index(drop= False).rename(columns= {"index":"cod_uf"})
log_lambda08= log_lambda08.T.reset_index(drop= False).rename(columns= {"index":"cod_uf", 0:"log_lambda"})
ipea08= pd.read_excel('/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/input/ipea/2008/dados_ipea_2008.xlsx').drop(["uf_name", "year"], axis= "columns").rename(columns= {"uf_code":"cod_uf"})
ipea08['cod_uf'] = ipea08['cod_uf'].astype('str')
dt_share= pd.read_csv(f"/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/output/dados_processados/2008/main_moments/data_share.csv", sep=";", decimal= ",").rename(columns= {"uf":"cod_uf"})
dt_share["cod_uf"]= dt_share["cod_uf"].astype(str)
y08["cod_uf"]= y08["cod_uf"].astype(str)


dfs = [results08, log_lambda08, KeyFacts08, ipea08, dt_share, y08.drop("uf", axis= "columns")]
result_panel_2008 = reduce(lambda left, right: left.merge(right, how='left', on='cod_uf'), dfs)


del results08, KeyFacts08, log_lambda08, ipea08, dt_share, y08, dfs 


####################
# set 2017 data
####################
results17.insert(0, "year", 2017)
KeyFacts17= KeyFacts17.reset_index(drop= False).rename(columns= {"index":"cod_uf"})
log_lambda17= log_lambda17.T.reset_index(drop= False).rename(columns= {"index":"cod_uf", 0:"log_lambda"})
ipea17= pd.read_excel('/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/input/ipea/2017/dados_ipea_2017.xlsx').drop(["uf_name", "year"], axis= "columns").rename(columns= {"uf_code":"cod_uf"})
ipea17['cod_uf'] = ipea17['cod_uf'].astype('str')
dt_share= pd.read_csv(f"/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/output/dados_processados/2017/main_moments/data_share.csv", sep=";", decimal= ",").rename(columns= {"uf":"cod_uf"})
dt_share["cod_uf"]= dt_share["cod_uf"].astype(str)
y17["cod_uf"]= y17["cod_uf"].astype(str)


dfs = [results17, log_lambda17, KeyFacts17, ipea17, dt_share, y17.drop("uf", axis= "columns")]
result_panel_2017 = reduce(lambda left, right: left.merge(right, how='left', on='cod_uf'), dfs)


del results17, KeyFacts17, log_lambda17, ipea17, dt_share, y17, dfs





panel_welfare = pd.concat( [result_panel_2002, result_panel_2008, result_panel_2017], ignore_index=True )



panel_welfare.to_csv("/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/output/panel_data/welfare_panel.csv")


panel_welfare.info()


