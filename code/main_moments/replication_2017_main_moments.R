# Date: December, 2025
# Author: Thiago Lobo

# Baseline Parameters ##########################################################

year= 2017

# age grid
a_grid <- 1:100 # setting max at 100 (although, for leisure observation indicates up to 105)
StartAge    = 1
MaxAge      = 100

# work disutility
theta= 6.219059

# baseline parameters
beta = 0.99 # JK parameter: Beta = 0.96

# Set Frisch Elasticity (epsilon = 2.48           # Frisch elasticity --> estou repetindo temporariamente aqui para testar cenários )
epsilon = 1           # Frisch elasticity --> estou repetindo temporariamente aqui para testar cenários
ee      = (1+epsilon)/epsilon
# g       = 0.042                # J&K hypothesis
g       = 0.013                # Rounding 1.27% growth (Nakabashi)
ValueofLife = 1.31 * 1.77

# vector of discount factor beta
betaToTheA <- numeric(length(a_grid))
for (a in seq_along(a_grid)) {
  betaToTheA[a] <- beta^(a - 1)
}


# POF Notes ###########################################################

# files
# cadastro_produto            <- read_csv2(paste0(folder, "cadastro_produto.csv"), show_col_types = FALSE)
# condicoes_vida              <- read_csv2(paste0(folder, "condicoes_vida.csv"), show_col_types = FALSE)
# domicilio                   <- read_csv2(paste0(folder, "domicilio.csv"), show_col_types = FALSE)
# inventario                  <- read_csv2(paste0(folder, "inventario.csv"), show_col_types = FALSE)
# outros_rendimentos          <- read_csv2(paste0(folder, "outros_rendimentos.csv"), show_col_types = FALSE)
# rendimento_trabalhoa        <- read_csv2(paste0(folder, "rendimento_trabalhoa.csv"), show_col_types = FALSE)
# servico_nao_monetario_pof2 <- read_csv2(paste0(folder, "servico_nao_monetario_pof2.csv"), show_col_types = FALSE)
# servico_nao_monetario_pof4 <- read_csv2(paste0(folder, "servico_nao_monetario_pof4.csv"), show_col_types = FALSE)


# Library ######################################################################
library(readr)
library(dplyr)
library(readxl)
library(stringr)


# Working directory ############################################################
setwd('/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence')

# Individual data (POF: morador) ###############################################

# upload file
morador <- read_delim(
  "output/basedosdados/pof_2017/morador.csv",
  delim = ";",
  locale = locale(decimal_mark = "."),
  show_col_types = FALSE
)

# keep main columns
morador <- morador %>% select(
  sigla_uf, situacao, id_unidade_primaria_amostragem, id_domicilio,
  id_unidade_consumo, idade, sexo, raca_cor, peso, peso_final,
  renda_total, renda_nao_monetaria_per_capita, renda_monetaria_per_capita, renda_disponivel_per_capita
)

# set key for join
morador$id_unidade_consumo= as.character(morador$id_unidade_consumo)

# Cadastro Produto #############################################################

# upload file
cadastro_produtos <- read_excel(
  path  = "output/basedosdados/cadastro_produto_2017.xlsx",
  sheet = "cadastro_produto_2017"
)

# rename 
cadastro_produtos <- cadastro_produtos %>% rename(id_tipo_despesa = V9001)

# keep main variables
cadastro_produtos= cadastro_produtos[c("id_tipo_despesa", "bundle", "share")]

# assess duplicates
## duplicados= cadastro_produtos %>% group_by(id_tipo_despesa) %>% filter(n() > 1) %>% arrange(id_tipo_despesa)

# remove duplicates ()
cadastro_produtos <- cadastro_produtos %>% distinct()

# assure same key
cadastro_produtos <- cadastro_produtos %>% mutate(id_tipo_despesa = as.character(id_tipo_despesa))


# Expense data #################################################################

# function to harmonize data
criar_uf_codigo <- function(df, col_sigla = "sigla_uf") {
  
  # dicionário sigla -> código IBGE
  mapa_uf <- c(
    "RO" = 11,
    "AC" = 12,
    "AM" = 13,
    "RR" = 14,
    "PA" = 15,
    "AP" = 16,
    "TO" = 17,
    "MA" = 21,
    "PI" = 22,
    "CE" = 23,
    "RN" = 24,
    "PB" = 25,
    "PE" = 26,
    "AL" = 27,
    "SE" = 28,
    "BA" = 29,
    "MG" = 31,
    "ES" = 32,
    "RJ" = 33,
    "SP" = 35,
    "PR" = 41,
    "SC" = 42,
    "RS" = 43,
    "MS" = 50,
    "MT" = 51,
    "GO" = 52,
    "DF" = 53
  )
  
  # criar coluna uf
  df$uf <- unname(mapa_uf[as.character(df[[col_sigla]])])
  
  # checagem de siglas não mapeadas
  siglas_na <- unique(df[[col_sigla]][is.na(df$uf)])
  if (length(siglas_na) > 0) {
    warning(
      paste(
        "Siglas de UF não reconhecidas:",
        paste(siglas_na, collapse = ", ")
      )
    )
  }
  
  return(df)
}

# upload file aluguel_estimado
aluguel_estimado <- read_delim("output/basedosdados/pof_2017/aluguel_estimado.csv",
                               delim = ";", locale = locale(decimal_mark = "."), show_col_types = FALSE)


# uploado caderneta_coletiva
caderneta_coletiva <- read_delim("output/basedosdados/pof_2017/caderneta_coletiva.csv",
                                 delim = ";", locale = locale(decimal_mark = "."), show_col_types = FALSE)


# upload despesa_coletiva
despesa_coletiva <- read_delim("output/basedosdados/pof_2017/despesa_coletiva.csv",
                               delim = ";", locale = locale(decimal_mark = "."), show_col_types = FALSE)

#upload despesa_individual
despesa_individual <- read_delim("output/basedosdados/pof_2017/despesa_individual.csv",
                                 delim = ";", locale = locale(decimal_mark = "."), show_col_types = FALSE)

# rename aluguel_estimado
aluguel_estimado <- aluguel_estimado %>%
  rename(
    id_tipo_despesa               = V9001,
    forma_aquisicao               = V9002,
    ultimo_mes_despesa            = V9010,
    qtde_meses                    = V9011,
    valor_despesa_UC              = V8000,
    valor_despesa_deflacionado_UC = V8000_deflacionado
  )


# rename caderneta_coletiva
caderneta_coletiva <- caderneta_coletiva %>%
  rename(
    forma_aquisicao                = V9002,
    local_aquisicao                = V9004,
    unidade_medida                 = V9007,
    peso_volume_adquirido          = V9009,
    qtde_adquirida                 = V9005,
    valor_despesa_UC               = V8000,
    valor_despesa_deflacionado_UC  = V8000_deflacionado
  )


# rename despesa_coletiva
despesa_coletiva <- despesa_coletiva %>%
  rename(
    id_tipo_despesa                      = V9001,
    forma_aquisicao                      = V9002,
    local_aquisicao                      = V9004,
    qtde_consumida_eletricidade          = V9005,
    ultimo_mes_despesa                   = V9010,
    qtde_meses                           = V9011,
    estado_produto                       = V9012,
    tipo_servico_domestico               = V1905,
    valor_despesa_UC                     = V8000,
    valor_despesa_INSS_UC                = V1904,
    valor_despesa_deflacionado_UC        = V8000_deflacionado,
    valor_despesa_INSS_deflacionado_UC   = V1904_deflacionado
  )


# rename despesa_individual
despesa_individual <- despesa_individual %>%
  rename(
    id_tipo_despesa                = V9001,
    forma_aquisicao                = V9002,
    local_aquisicao                = V9004,
    ultimo_mes_despesa             = V9010,
    qtde_meses                     = V9011,
    estado_produto                 = V9012,
    motivo_viagem                  = V4104,
    origem_despesa_viagem          = V4105,
    valor_despesa_UC               = V8000,
    valor_despesa_deflacionado_UC  = V8000_deflacionado
  )

# define main columns (dropped: "valor_despesa_UC", "indicador_imputacao_valor", and "id_codigo_5_bd")
cols= c("sigla_uf", "sigla_uf_nome", 
        "id_domicilio", "id_unidade_consumo", "peso", "peso_final",
        "id_quadro", "fator_anualizacao", "id_tipo_despesa",
        "valor_despesa_deflacionado_UC")


# keep main columns
aluguel= aluguel_estimado[c(cols)]
cadernetaC= caderneta_coletiva[c(cols)]
despesaC= despesa_coletiva[c(cols)]
despesaI= despesa_individual[c(cols)]

# correct columns classes
aluguel <- aluguel %>%
  mutate(
    id_quadro           = as.character(id_quadro),
    id_tipo_despesa     = as.character(id_tipo_despesa),
    id_domicilio        = as.character(id_domicilio),
    id_unidade_consumo  = as.character(id_unidade_consumo)
  )

cadernetaC <- cadernetaC %>%
  mutate(
    id_quadro           = as.character(id_quadro),
    id_tipo_despesa     = as.character(id_tipo_despesa),
    id_domicilio        = as.character(id_domicilio),
    id_unidade_consumo  = as.character(id_unidade_consumo)
  )

despesaC <- despesaC %>%
  mutate(
    id_quadro           = as.character(id_quadro),
    id_tipo_despesa     = as.character(id_tipo_despesa),
    id_domicilio        = as.character(id_domicilio),
    id_unidade_consumo  = as.character(id_unidade_consumo)
  )

despesaI <- despesaI %>%
  mutate(
    id_quadro           = as.character(id_quadro),
    id_tipo_despesa     = as.character(id_tipo_despesa),
    id_domicilio        = as.character(id_domicilio),
    id_unidade_consumo  = as.character(id_unidade_consumo)
  )

# bind data
data_expense <- bind_rows(aluguel, cadernetaC, despesaC, despesaI)

# clean memory
remove(aluguel_estimado, caderneta_coletiva, despesa_coletiva, despesa_individual)
remove(aluguel, cadernetaC, despesaC, despesaI)

# join with cadastro produtos
data_expense <- data_expense %>% left_join(cadastro_produtos, by = "id_tipo_despesa")

# set total ANNUAL expense
data_expense$despesa_anual_def= data_expense$fator_anualizacao * data_expense$valor_despesa_deflacionado_UC

# uf code
data_expense <- criar_uf_codigo(data_expense)


# save to folder
write.csv2(
  data_expense,
  file = "output/dados_processados/2017/main_moments/data_expense.csv",
  row.names = FALSE
)

# clean memory
remove(cadastro_produtos, cols)

# Consumption data #############################################################

# keep consumption bundle (bundle == yes)
## data_expense= data_expense %>% subset(data_expense$bundle=="yes")

# keep main "quadros"
data_expense <- data_expense %>% filter(!id_quadro %in% c(53, 54, 55, 56, 57, 14, 29, 42))

# set consumption data
hh_consumption <- data_expense %>% 
  group_by(id_unidade_consumo) %>%
  summarise(
    despesa_anual_def_total = sum(despesa_anual_def, na.rm = TRUE),
    .groups = "drop"
  )

# rename consumption expense
names(hh_consumption)[2]= "consumo_anual_def_domicilio"


# set individual consumption (+ avg income - "just repeats the value")
individuals_per_hh <- morador %>%
  group_by(id_unidade_consumo) %>%
  summarise(
    n_obs = n(),
    renda_disponivel_per_capita_media = mean(renda_disponivel_per_capita, na.rm = TRUE),
    
    renda_disponivel_per_capita_media = mean(renda_disponivel_per_capita, na.rm = TRUE),
    renda_monetaria_per_capita_media  = mean(renda_monetaria_per_capita,  na.rm = TRUE),
    .groups = "drop"
  )

# set average consumption per person/household
hh_consumption= individuals_per_hh %>% left_join(hh_consumption, by= "id_unidade_consumo")

# set average hh consumption
hh_consumption$consumo_medio_anual_def= hh_consumption$consumo_anual_def_domicilio/hh_consumption$n_obs
hh_consumption$consumo_medio_anual_def_robust= hh_consumption$consumo_anual_def_domicilio/sqrt(hh_consumption$n_obs)

# consumption data
data_consumption= morador %>% left_join(hh_consumption, by= "id_unidade_consumo")

# share consumption (annual basis)
data_consumption$share_full_income= data_consumption$consumo_medio_anual_def/ (12*data_consumption$renda_disponivel_per_capita_media)
data_consumption$share_monetary_income= data_consumption$consumo_medio_anual_def/ (12*data_consumption$renda_nao_monetaria_per_capita)

# clean memory
remove(data_expense, hh_consumption, individuals_per_hh, morador)

# remove NA's (approx 6 observations from more than 178,000)
data_consumption <- data_consumption %>% drop_na()

# remove zero income (23 observations)
data_consumption <- data_consumption[data_consumption$renda_disponivel_per_capita_media != 0, ]
data_consumption <- data_consumption[data_consumption$renda_monetaria_per_capita_media != 0, ]


# uf code
data_consumption <- criar_uf_codigo(data_consumption)


# save to folder
write.csv2(
  data_consumption,
  file = "output/dados_processados/2017/main_moments/data_consumption.csv",
  row.names = FALSE
)


# sanity check
# data_consumption %>%
#  filter(renda_disponivel_per_capita == 0) %>%
#   summarise(n_zeros = n())

summary(data_consumption)

# Leisure data #################################################################

# upload file
pnad <- read_delim(
  "output/basedosdados/pnad/pnadc_2017.csv",
  delim = ";",
  locale = locale(decimal_mark = "."),
  trim_ws = TRUE,
  col_types = cols(
    id_domicilio = col_character(),
    id_uf        = col_character(),
    trimestre    = col_integer(),
    VD2003       = col_double(),
    V1028        = col_double(),
    VD4019       = col_double(),
    VD4020       = col_double(),
    V2009        = col_integer(),
    V4039        = col_double(),
    V1027        = col_double(),
    V4056        = col_double(),
    V4062        = col_double()   # ← AQUI está a correção-chave
  ),
  show_col_types = FALSE
)

# rename variables
pnad <- pnad %>%
  rename(
    nr_moradores               = VD2003,
    peso_pessoas               = V1028,
    rend_habitual_mensal       = VD4019,
    rend_efetivo               = VD4020,
    idade                      = V2009,
    peso_amostral              = V1027,
    horas_trabalho_principal   = V4039,
    horas_trabalho_secundario  = V4056,
    horas_trabalho_outros      = V4062
  )


# replace NaN (non workers) with zero
pnad <- pnad %>%
  mutate(
    across(
      c(
        idade,
        horas_trabalho_principal,
        horas_trabalho_secundario,
        horas_trabalho_outros
      ),
      ~ replace(., is.na(.) | is.nan(.), 0)
    )
  )


# compute leisure
pnad$leisure= (5840 - ((pnad$horas_trabalho_principal + pnad$horas_trabalho_secundario + pnad$horas_trabalho_outros) * 52)) / 5840

# leisure data
leisure_data= pnad[c("id_uf", "id_domicilio", "idade", "peso_pessoas", "leisure", "nr_moradores", "horas_trabalho_principal", "horas_trabalho_secundario", "horas_trabalho_outros")]

# save to folder
write.csv2(
  leisure_data,
  file = "output/dados_processados/2017/main_moments/leisure_data.csv",
  row.names = FALSE
)

# clean memory
remove(pnad)

# Share data (POF by uf) #######################################################

# set aggregated data
data_share <- data_consumption %>%
  group_by(uf) %>%
  summarise(
    consumo_medio_anual_def = weighted.mean(consumo_medio_anual_def, peso_final, na.rm = TRUE),
    renda_disponivel_anual_pc = weighted.mean(renda_disponivel_per_capita_media * 12, peso_final, na.rm = TRUE),
    renda_monetaria_anual_pc  = weighted.mean(renda_monetaria_per_capita_media * 12, peso_final, na.rm = TRUE),
    .groups = "drop"
  )


# head(data_consumption[c("consumo_medio_anual_def", "renda_disponivel_per_capita_media", "renda_monetaria_per_capita_media")])

# compute share
data_share$share_full_income_uf= data_share$consumo_medio_anual_def/data_share$renda_disponivel_anual_pc
data_share$share_monetary_income_uf= data_share$consumo_medio_anual_def/data_share$renda_monetaria_anual_pc

# rename variables
data_share <- data_share %>%
  rename(
    uf                     = uf,
    cons_pc_anual          = consumo_medio_anual_def,
    renda_disp_pc_anual    = renda_disponivel_anual_pc,
    renda_mon_pc_anual     = renda_monetaria_anual_pc,
    cons_share_total       = share_full_income_uf,
    cons_share_monetary    = share_monetary_income_uf
  )

# save to folder
write.csv2(
  data_share,
  "output/dados_processados/2017/main_moments/data_share.csv",
  row.names = FALSE
)


# Macro data (IPEA) #############################################################

# upload file
ipea <- read_excel("input/ipea/2017/dados_ipea_2017.xlsx")

ipea$pib_pc = (ipea$pib / ipea$pop) * 1000

# Other years for comparison
## ipea2002 <- read_excel("input/ipea/2002/dados_ipea_2002.xlsx")
## ipea2002$pib_pc = (ipea2002$pib / ipea2002$pop) * 1000
## ipea2008 <- read_excel("input/ipea/2008/dados_ipea_2008.xlsx")
## ipea2008$pib_pc = (ipea2008$pib / ipea2008$pop) * 1000


# Mortality rate ###############################################################

# Note: last available data for "Tabua de Sobrevivência" is 2010 -- thus, 2017 weinterpolated using data from 1980 to 2010.

# set input folder 
base_dir <- '/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/BeyondGPD [original]/WorkInProgress/Data/TabuaMortalidade/processed_data'

# set target (year) for interpolation
target_year <- 2017

# set output folder
out_dir <- file.path('/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/output/mortality_rate', as.character(target_year))

# creates directory
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

# define list of states (uses last year of the available data as reference)
files_2010 <- list.files(file.path(base_dir, "2010"),
                         pattern = "^mortality_rate_",
                         full.names = FALSE)

# set vector of states
ufs <- sub("^mortality_rate_", "", files_2010)

# sets function to upload file
read_one <- function(year, uf) {
  path <- file.path(base_dir, as.character(year), paste0("mortality_rate_", uf))
  
  raw <- read_delim(
    path,
    delim = ";",
    col_types = cols(.default = col_character()),
    locale = locale(decimal_mark = "."),
    trim_ws = TRUE,
    show_col_types = FALSE
  )
  
  names(raw) <- str_replace_all(names(raw), "\ufeff", "")
  names(raw) <- str_trim(names(raw))
  
  out <- raw %>%
    transmute(
      Age = as.integer(parse_double(Age)),                 # <- aqui
      `Survival Rate` = parse_double(`Survival Rate`)
    )
  
  out
}


uf = ""

# loop for all states
for (uf in ufs) {
  
  # set years of data available (ID 17 for "TO")
  years_in <- if (uf == "TO") c(1990, 2000, 2010) else c(1980, 1990, 2000, 2010)
  
  # stacks 4 years of available data for each uf 
  tabs <- lapply(years_in, function(yr) {
    df <- read_one(yr, uf)
    names(df)[names(df) == "Survival Rate"] <- as.character(yr)
    df
  })
  
  # Junta por Age (todas têm a mesma grade, então merge é direto)
  wide <- Reduce(function(x, y) merge(x, y, by = "Age", all = TRUE), tabs)
  
  # Interpola/extrapola por idade (linha a linha)
  S_target <- apply(wide[, -1], 1, function(y) {
    y <- as.numeric(y)
    ok <- !is.na(y)
    
    if (sum(ok) >= 2) {
      approx(x = years_in[ok], y = y[ok],
             xout = target_year, method = "linear", rule = 2)$y
    } else if (sum(ok) == 1) {
      y[ok][1]
    } else {
      NA_real_
    }
  })
  
  # Limita em [0,1] por segurança
  S_target <- pmin(pmax(S_target, 0), 1)
  
  
  out <- data.frame(Age = wide$Age, `Survival Rate` = S_target)
  
  idade_max_esperada <- 100

  idade_max_atual <- max(out$Age, na.rm = TRUE)
  
  idades_faltantes <- if (idade_max_atual < idade_max_esperada) {
    (idade_max_atual + 1):idade_max_esperada
  } else {
    integer(0)
  }
    
  if (length(idades_faltantes) > 0) {
    linhas_novas <- tibble(
      Age = idades_faltantes,
      Survival.Rate = 0
    )
    
    out <- out %>%
      bind_rows(linhas_novas) %>%
      arrange(Age)
  }
  
  # drop age 0
  out= out %>% subset(out$Age>0)
  
  # clean memory
  remove(idade_max_esperada, idade_max_atual, idades_faltantes, linhas_novas)
  
  # Salva
  write_delim(out,
              file.path(out_dir, paste0("mortality_rate_", uf, ".csv")),
              delim = ";")
  
  # Salva >>> replicando na pasta que eu acho que é a oficial
  write_delim(out,
              paste0("/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/output/dados_processados/2017/TabuaMortalidade/mortality_rate_", uf, ".csv"),
              delim = ";")
  
  message("OK: ", uf)
}

# clean memory
remove(uf, out, tabs, wide, base_dir, files_2010, out_dir, S_target, target_year, ufs, years_in, read_one)

# Compute Main Moments #########################################################

# set uf (must vary together when loop)
for (i in seq_len(nrow(ipea)))
{
  
  # subset state
  uf   <- ipea$uf_code[i]
  uf_n <- ipea$uf_name[i]
  
  # --- seu código aqui ---
  print(paste("Rodando UF:", uf_n, "-", uf))

  # subset leisure data (uf)
  uf_pnad <- leisure_data %>% subset(leisure_data$id_uf == uf)
  
  # subset income per capita (uf) - IPEA
  uf_ipea <- ipea %>% subset(ipea$uf_name== uf_n)
  
  # subset aggregated share (uf) - POF aggregation
  uf_share <- data_share %>% subset(data_share$uf== uf)
  
  # extract leisure variables
  hhidL   <- uf_pnad$id_domicilio
  hhsizeL <- uf_pnad$nr_moradores
  ageL    <- uf_pnad$idade
  leisure <- uf_pnad$leisure
  weightL <- uf_pnad$peso_pessoas
  
  # subset consumption data (uf)
  uf_consumption <- data_consumption %>% subset(data_consumption$sigla_uf == uf_n)
  
  # extract consumption variables
  hhidC    <- uf_consumption$id_unidade_consumo
  hhsizeC  <- uf_consumption$n_obs
  ageC     <- uf_consumption$idade
  hhexpC   <- uf_consumption$consumo_anual_def_domicilio ### <= corrigido para consumo anual do domicilio (e não "pc" ou médio)
  weightC  <- uf_consumption$peso_final
  
  # sample weight correction (standardalization)
  weightL= weightL/sum(weightL)
  weightC= weightC/sum(weightC)
  
  # CONSUMPTION demographic adjustment (one weight for each age)
  weight_barC <- numeric(length(weightC)) # setting the weight vector
  tot_weightC <- numeric(100) # setting ages
  
  a_s = 30
  
  for (a_s in a_grid) # loop for each age
    {
    index <- which(ageC == a_s)
    
    if (length(index) > 0)
      {
      tot_weightC[a_s] <- sum(weightC[index])   
      weight_barC[index]   <- weightC[index] / tot_weightC[a_s]
    }
    }
  
  remove(a_s, index) # clean memory
  
  ## tapply(weight_barC, ageC, sum) # consistency check, if necessary
  
  # LEISURE demographic adjustment (one weight for each age)
  weight_barL <- numeric(length(weightL)) # setting the weight vector
  tot_weightL <- numeric(100) # setting ages
  
  for (a_s in a_grid) # loop for each age
  {
    index <- which(ageL == a_s)
    
    if (length(index) > 0)
    {
      tot_weightL[a_s] <- sum(weightL[index])   
      weight_barL[index]   <- weightL[index] / tot_weightL[a_s]
    }
  }
  
  remove(a_s, index) # clean memory
  
  ## tapply(weight_barL, ageL, sum) # consistency check, if necessary
  
  # set consumption vector
  microC= uf_consumption$consumo_medio_anual_def # <<== aqui está o consumo per capita
  
  # private expenditure (share aggregated POF)
  C= uf_share$cons_share_total * uf_ipea$pib_pc
  
  # government expenditure (in 1,000)
  G= (uf_ipea$despesas_correntes/uf_ipea$pop)
  
  # set total consumption
  Ctotmicro   = sum(weightC * microC)
  
  # set consumption (>> skipped the calibration check - come back later<<)
  consump     = microC * (C/Ctotmicro) + G      # <<== fórmula correta
  
  ## check agreggation:
  ### sum(weightC*consump) - (C+G)
  
  # consumption in relative terms 
  C_ref= as.numeric((data_share %>% dplyr::filter(uf == 35) %>% dplyr::select(cons_share_total)) * (ipea %>% dplyr::filter(uf_name== "SP") %>% dplyr::select(pib_pc)))
  G_ref= as.numeric((ipea %>% dplyr::filter(uf_name== "SP") %>% dplyr::select(despesas_correntes)) / (ipea %>% dplyr::filter(uf_name== "SP") %>% dplyr::select(pop)))
  cbarRefYear= C_ref + G_ref
  consump= consump/cbarRefYear

  # upload uf mortality
  uf_mortality <- read_delim(
    paste0("output/mortality_rate/2017/mortality_rate_", uf_n, ".csv"),
    delim = ";",
    locale = locale(decimal_mark = "."),
    show_col_types = FALSE
  )
  
  # set survival rate vector
  Sa= uf_mortality$Survival.Rate
  
  # lower case survival rate (discounted survival rate)
  sa= (Sa * betaToTheA) /sum(Sa * betaToTheA)
  
  # normalizing Sa to first (why I did this after coding lower case sa? I did this in 2009)
  Sa= Sa/Sa[1]
  
  # main moments main variables 
  ca     <- numeric(MaxAge)
  la     <- numeric(MaxAge)
  logca  <- numeric(MaxAge)
  vofla  <- numeric(MaxAge)
  la2    <- numeric(MaxAge)
  logca2 <- numeric(MaxAge)
  
  # CONSUMPTION main moment variables (i.e. at each age)
  for (a in StartAge:MaxAge) {
    
    index <- which(ageC == a)
    
    if (length(index) > 0) {
      
      # discount factor at age a
      fator  <- exp(g * (a - StartAge))
      
      # consumption at age a
      ca[a] <- sum(weight_barC[index] * consump[index] * fator, na.rm = TRUE)
      
      # log consumption at age a
      logca[a]  <- sum(weight_barC[index] * log(consump[index] * fator), na.rm = TRUE)
      
      # log consumption sqiared at age a
      logca2[a] <- sum(weight_barC[index] * (log(consump[index] * fator))^2, na.rm = TRUE)
      
    }
  }
  
  
  # LEISURE main moment variables (i.e. at each age)
  for (a in StartAge:MaxAge) {
  
    index <- which(ageL == a)
    
    if (length(index) > 0) {
  
      la[a] <- sum(weight_barL[index] * leisure[index], na.rm = TRUE)
      
      la2[a] <- sum(weight_barL[index] * (leisure[index])^2, na.rm = TRUE)
      
      vofla[a] <- sum(weight_barL[index] * ((-theta / ee) * (1 - leisure[index])^ee), na.rm = TRUE)
    }
  }
  
  # set dataframe
  uf_data_mainmoments <- data.frame(
    age        = a_grid,
    ca         = ca,
    la         = la,
    la2        = la2,
    logca      = logca,
    logca2     = logca2,
    vofla      = vofla,
    tot_weightL= tot_weightL,
    sa         = sa,
    Sa         = Sa
  )

  # save to folder
  write_csv(uf_data_mainmoments, paste0("output/main_moments/full_income/2017/main_moments_", uf, ".csv") )
}
  
# End ##########################################################################
