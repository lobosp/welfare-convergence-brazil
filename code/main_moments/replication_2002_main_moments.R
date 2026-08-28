# Date: December, 2025
# Author: Thiago Lobo


# Baseline Parameters ##########################################################

year= 2002

# age grid
a_grid <- 1:100 # setting max at 100 (although, for leisure observation indicates up to 105)
StartAge    = 1
MaxAge      = 100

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

# POF Notes ####################################################################

# files to upload
## domicilio              → T_DOMICILIO [não é necessário]
## morador                → T_MORADOR [ok]
## condicoes_de_vida      → T_CONDICOES_DE_VIDA [não é necessário]
## inventario             → T_INVENTARIO [não é necessário]
## despesa_90dias         → T_DESPESA_90DIAS [ok]
## despesa_12meses        → T_DESPESA_12MESES [ok]
## outras_despesas        → T_OUTRAS_DESPESAS [ok]
## servico_doms           → T_SERVICO_DOMS [ok]
## caderneta_despesa      → T_CADERNETA_DESPESA [ok]
## despesa_individual      → T_DESPESA [ok]
## despesa_veiculo        → T_DESPESA_VEICULO [ok]
## rendimentos            → T_RENDIMENTOS [não é necessário]
## outros_reci            → T_OUTROS_RECI [não é necessário]
## despesas_especiais     → T_DESPESA_ESP 


# Library ######################################################################
library(readr)
library(dplyr)
library(readxl)
library(stringr)

# Functions ####################################################################

# function to import data
importar_pof= function(year, filename, nome_base)
{
  # set file
  root= '/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/BeyondGPD [original]/'
  file_data= paste0('/WorkInProgress/Data/POF/', year, '/Dados/', filename)
  file_layout= '/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/BeyondGPD [original]/WorkInProgress/Layout/layout.xlsx'
  
  # set and filter layout file
  layout <- read_excel(file_layout, sheet = paste0("layout_POF_", year))
  layout <- layout %>% subset(layout$Base == nome_base)
  
  # set width
  width <- as.numeric(layout$Tamanho)
  
  # upload file
  dados <- read.fwf(
    file = paste0(root, file_data),
    widths = width,
    stringsAsFactors = FALSE,
    encoding = "Latin1"
  )
  
  # column names
  names(dados)= layout$Variável
  
  # set household id
  if (year==2002)
  {
    dados <- dados %>%
      mutate(
        hhid = paste0(
          as.character(`CÓDIGO DA UF`),
          as.character(`NÚMERO SEQÜENCIAL`),
          as.character(`DV DO SEQÜENCIAL`),
          as.character(`NÚMERO DO DOMICÍLIO`),
          as.character(`ESTRATO GEOGRÁFICO`)
        )
      )
  }
  
  
  # set household id
  if (year==2008)
  {
    dados <- dados %>%
      mutate(
        hhid = paste0(
          as.character(`CÓDIGO DA UF`),
          as.character(`NÚMERO SEQUENCIAL`),
          as.character(`DV DO SEQUENCIAL`),
          as.character(`NÚMERO DO DOMICÍLIO`),
          as.character(`ESTRATO GEOGRÁFICO`)
        )
      )
  }
  
  return(dados)
  
}


# Working directory ############################################################
setwd('/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence')

# Morador (income data) ########################################################

# set file
if (year==2002) {arquivo=  "T_MORADOR.TXT"}
if (year==2008) {arquivo=  "T_MORADOR_S.TXT"}

# upload data
dados_morador <- importar_pof(year, arquivo, 'morador')

# base temporária para analisar a relação entre os códigos (número max(UC) = 33)
# temp= dados_morador[c("NÚMERO DA UC", "NÚMERO DO DOMICÍLIO"  , "hhid")]
# max(temp["NÚMERO DO DOMICÍLIO"])

# setting data for theta calculation
dados_salario_real <- dados_morador[c("hhid", "IDADE CALCULADA" , "RENDA TOTAL MENSAL DA UC", "FATOR DE EXPANSÃO2(DOMICÍLIO)")]

# keep main columns
if (year==2002) {dados_morador <- dados_morador[c("hhid", "FATOR DE EXPANSÃO2(DOMICÍLIO)", "RENDA TOTAL MENSAL DA UC", "IDADE CALCULADA")]}
if (year==2008){dados_morador <- dados_morador[c("hhid", "FATOR DE EXPANSÃO 2 (AJUSTADO P/ ESTIMATIVAS)", "RENDA TOTAL MENSAL DA UC", "IDADE CALCULADA EM ANOS")]}

# set names
names(dados_morador)= c("hhid", "peso_final", "hh_full_income_month", "idade")

# moradores
qtde_morador_por_hh <- dados_morador %>% count(hhid, name = "n_linhas_hh")
names(qtde_morador_por_hh)[2]= "obs"

# keep only one register per household
## dados_morador <- dados_morador %>% distinct(hhid, .keep_all = TRUE)

# full income variable
dados_morador$hh_full_income <- dados_morador$hh_full_income_month * 12

# merge to get number of people per hhid
dados_morador <- dados_morador %>% left_join(qtde_morador_por_hh, by = "hhid")

# set full income per capita
dados_morador$renda_disponivel_per_capita <- dados_morador$hh_full_income / dados_morador$obs

# clean memory
remove(arquivo, qtde_morador_por_hh)

# Expense data (data upload) ###################################################

POF2008_ajuste_coluns= function(year, data)
{
  if (year==2008)
    {
    data$`VALOR DEFLACIONADO ANUALIZADO`= data$`FATOR DE ANUALIZAÇÃO` * data$`VALOR DA DESPESA DEFLACIONADO`
    data= data[c('hhid', 'CÓDIGO DA UF', "NÚMERO DO QUADRO", 'FATOR DE EXPANSÃO 2 (AJUSTADO P/ ESTIMATIVAS)', 'CÓDIGO DO ITEM',  "VALOR DEFLACIONADO ANUALIZADO")]
    }
  
  return(data)
}

# set main columns
if (year==2002) {colunas= c('hhid', 'CÓDIGO DA UF', "NÚMERO DO QUADRO", 'FATOR DE EXPANSÃO2(DOMICÍLIO)', 'CÓDIGO DO ITEM',  "VALOR DEFLACIONADO ANUALIZADO")}
if (year==2008) {colunas= c('hhid', 'CÓDIGO DA UF', "NÚMERO DO QUADRO", 'FATOR DE EXPANSÃO 2 (AJUSTADO P/ ESTIMATIVAS)', 'CÓDIGO DO ITEM', "FATOR DE ANUALIZAÇÃO", "VALOR DA DESPESA DEFLACIONADO")}


# upload caderneta de despesas
if (year==2002) {arquivo=  "T_CADERNETA_DESPESA.TXT"}
if (year==2008) {arquivo=  "T_CADERNETA_DESPESA_S.TXT"}
caderneta_despesas= importar_pof(year, arquivo, 'caderneta_despesa')
print(head(caderneta_despesas[c("NÚMERO DO QUADRO", "FATOR DE ANUALIZAÇÃO")]))
caderneta_despesas_principal= POF2008_ajuste_coluns(year, caderneta_despesas)
remove(arquivo)


# upload despesas 90 dias
if (year==2002) {arquivo=  "T_DESPESA_90DIAS.TXT"}
if (year==2008) {arquivo=  "T_DESPESA_90DIAS_S.TXT"}
despesas_90= importar_pof(year, arquivo, 'despesa_90dias')
print(head(despesas_90[c("NÚMERO DO QUADRO", "FATOR DE ANUALIZAÇÃO")]))
despesas_90_principal= POF2008_ajuste_coluns(year, despesas_90)
remove(arquivo)

# upload despesas 12 meses
if (year==2002) {arquivo=  "T_DESPESA_12MESES.TXT"}
if (year==2008) {arquivo=  "T_DESPESA_12MESES_S.TXT"}
despesas_12= importar_pof(year, arquivo, 'despesa_12meses')
print(head(despesas_12[c("NÚMERO DO QUADRO", "FATOR DE ANUALIZAÇÃO")]))
despesas_12_principal= POF2008_ajuste_coluns(year, despesas_12)
remove(arquivo)

# upload outras despesas
if (year==2002) {arquivo=  "T_OUTRAS_DESPESAS.TXT"}
if (year==2008) {arquivo=  "T_OUTRAS_DESPESAS_S.TXT"}
despesas_outras= importar_pof(year, arquivo, 'outras_despesas')
print(head(despesas_outras[c("NÚMERO DO QUADRO", "FATOR DE ANUALIZAÇÃO")]))
despesas_outras_principal=  POF2008_ajuste_coluns(year, despesas_outras)
remove(arquivo)

# upload serviços domicilio
if (year==2002) {arquivo=  "T_SERVICO_DOMS.TXT"}
if (year==2008) {arquivo=  "T_SERVICO_DOMS_S.TXT"}
servi_doms= importar_pof(year, arquivo, 'servico_doms')
print(head(servi_doms[c("NÚMERO DO QUADRO", "FATOR DE ANUALIZAÇÃO")]))
servi_doms_principal= POF2008_ajuste_coluns(year, servi_doms)
remove(arquivo)

# upload despesas indvidiual
if (year==2002) {arquivo=  "T_DESPESA.TXT"}
if (year==2008) {arquivo=  "T_DESPESA_INDIVIDUAL_S.TXT"}
despesa= importar_pof(year, arquivo, 'despesa_individual')
print(head(despesa[c("NÚMERO DO QUADRO", "FATOR DE ANUALIZAÇÃO")]))
despesa_principal= POF2008_ajuste_coluns(year, despesa)
remove(arquivo)

# upload despesa veiculo
if (year==2002) {arquivo=  "T_DESPESA_VEICULO.TXT"}
if (year==2008) {arquivo=  "T_DESPESA_VEICULO_S.TXT"}
despesa_veiculo= importar_pof(year, arquivo, 'despesa_veiculo')
print(head(despesa_veiculo[c("NÚMERO DO QUADRO", "FATOR DE ANUALIZAÇÃO")]))
despesa_veiculo_principal= POF2008_ajuste_coluns(year, despesa_veiculo)
remove(arquivo)

if (year==2002)
{
  arquivo=  "T_DESPESA_ESP.TXT"
  despesa_especiais= importar_pof(year, arquivo, 'despesa_especial_medicamento')
  despesa_especiais_principal= POF2008_ajuste_coluns(year, despesa_especiais)
  remove(arquivo)
  
}


dados_concatenados <- bind_rows(
        caderneta_despesas_principal = caderneta_despesas_principal,
        despesas_90_principal = despesas_90_principal,
        despesas_12_principal = despesas_12_principal,
        despesas_outras_principal = despesas_outras_principal,
        servi_doms_principal = servi_doms_principal,
        despesa_principal = despesa_principal,
        despesa_veiculo_principal = despesa_veiculo_principal,
        despesa_especiais_principal = despesa_especiais_principal,
        .id = "origem_base"
      )

# concatenate data and clean memory
# if (year == 2002)
#  {
#    dados_concatenados <- bind_rows(
#      caderneta_despesas_principal = caderneta_despesas_principal,
#      despesas_90_principal = despesas_90_principal,
#      despesas_12_principal = despesas_12_principal,
#      despesas_outras_principal = despesas_outras_principal,
#      servi_doms_principal = servi_doms_principal,
#      despesa_principal = despesa_principal,
#      despesa_veiculo_principal = despesa_veiculo_principal,
#      despesa_especiais_principal = despesa_especiais_principal,
#      .id = "origem_base"
#    )
#    rm(
#      caderneta_despesas,
#      caderneta_despesas_principal,
#      despesas_90,
#      despesas_90_principal,
#      despesas_12,
#      despesas_12_principal,
#      despesas_outras,
#      despesas_outras_principal,
#      servi_doms,
#      servi_doms_principal,
#      despesa,
#      despesa_principal,
#      despesa_veiculo,
#      despesa_veiculo_principal,
#      despesa_especiais,
#      despesa_especiais_principal
#    )
#    }
#  if (year == 2008)
#  {
#    dados_concatenados <- bind_rows(
#      caderneta_despesas_principal = caderneta_despesas_principal,
#      despesas_90_principal = despesas_90_principal,
#    despesas_12_principal = despesas_12_principal,
#      despesas_outras_principal = despesas_outras_principal,
#      servi_doms_principal = servi_doms_principal,
#      despesa_principal = despesa_principal,
#      despesa_veiculo_principal = despesa_veiculo_principal,
#      .id = "origem_base"
#    )
#    rm(
#      caderneta_despesas,
#      caderneta_despesas_principal,
#      despesas_90,
#      despesas_90_principal,
#      despesas_12,
#      despesas_12_principal,
#      despesas_outras,
#      despesas_outras_principal,
#      servi_doms,
#      servi_doms_principal,
#      despesa,
#      despesa_principal,
#      despesa_veiculo,
#      despesa_veiculo_principal
#      )
#  }


# Expense data (set variables) #################################################


# upload master products
produtos<- read_excel(
  "/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/BeyondGPD [original]/WorkInProgress/Layout/CadastroProdutos.xlsx",
  sheet = paste(year))

# produtos higienization
produtos <- produtos %>% subset(produtos$bundle == "yes")
produtos <- produtos %>% filter(!is.na(QUADRO))
produtos$id_concat <- paste(produtos$QUADRO, produtos$CODIGO, sep = "-")
produtos <- produtos %>% distinct(id_concat, .keep_all = TRUE)
produtos= produtos[c("id_concat", "bundle", "share")]

# set key to merge
dados_concatenados$id_concat <- paste(dados_concatenados$`NÚMERO DO QUADRO`, dados_concatenados$`CÓDIGO DO ITEM`, sep = "-")

# data expense (merge)
data_expense <- dados_concatenados %>% left_join(produtos, by = "id_concat")


# rename variables
if (year==2002)
{
  mapa_nomes <- c(
    "CÓDIGO DA UF"                  = "sigla_uf",
    "NÚMERO DO QUADRO"              = "id_quadro",
    "FATOR DE EXPANSÃO2(DOMICÍLIO)" = "peso_final",
    "CÓDIGO DO ITEM"                = "id_tipo_despesa",
    "VALOR DEFLACIONADO ANUALIZADO" = "despesa_anual_def",
    "hhid" = "id_unidade_consumo"
  )
}
if (year==2008)
{
  mapa_nomes <- c(
    "CÓDIGO DA UF"                  = "sigla_uf",
    "NÚMERO DO QUADRO"              = "id_quadro",
    "FATOR DE EXPANSÃO 2 (AJUSTADO P/ ESTIMATIVAS)" = "peso_final",
    "CÓDIGO DO ITEM"                = "id_tipo_despesa",
    "VALOR DEFLACIONADO ANUALIZADO" = "despesa_anual_def",
    "hhid" = "id_unidade_consumo"
  )
}

# check missing variables names
vars_ausentes <- setdiff(names(mapa_nomes), names(data_expense))
if (length(vars_ausentes) > 0) {
  message(
    "Variáveis NÃO encontradas na base: ",
    paste(vars_ausentes, collapse = ", ")
  )
}

# change only the identified variables
mapa_existente <- mapa_nomes[names(mapa_nomes) %in% names(data_expense)]

# set rename vector
mapa_rename <- setNames(
  names(mapa_existente),   # nomes antigos
  unname(mapa_existente)   # nomes novos
)

# rename variables 
data_expense <- data_expense %>%
  rename(any_of(mapa_rename)) %>%
  select(
    origem_base,
    id_unidade_consumo,
    sigla_uf,
    id_quadro,
    peso_final,
    id_tipo_despesa,
    despesa_anual_def,
    id_concat,
    bundle,
    share
  )

# used for consistency check
resumo_quadros <- data_expense %>%
  group_by(id_quadro) %>%
  summarise(
    n_linhas = n(),
    valor_total = sum(despesa_anual_def, na.rm = TRUE),
    .groups = "drop"
  )


# save to folder
write.csv2(
  data_expense,
  file = paste0("output/dados_processados/", year, "/main_moments/data_expense.csv"),
  row.names = FALSE
)

# clean memory
remove(mapa_existente, mapa_nomes, vars_ausentes, mapa_rename, produtos)

# Consumption data #############################################################

data_expense_bkp = data_expense

# keep consumption bundle (bundle == yes)
data_expense= data_expense %>% subset(data_expense$bundle=="yes")

# data_expense <- data_expense %>% subset(data_expense$bundle == "yes")
# não mudou o resultado
## if (year==2002) {quadros_excluir <- c(6, 11, 12, 15, 16, 17, 18, 33, 39, 40, 46, 47, 48, 51)}
## if (year==2008) {quadros_excluir <- c(11, 14, 15, 16, 17, 18, 33, 39, 46, 48, 51, 53, 54, 55, 56, 57)}

# exclude long run expenses
## data_expense <- data_expense %>% filter(!(id_quadro %in% quadros_excluir))

# set consumption data
hh_consumption <- data_expense %>% 
  group_by(sigla_uf, id_unidade_consumo) %>%
  summarise(
    consumo_anual_def_domicilio = sum(despesa_anual_def, na.rm = TRUE),
    .groups = "drop"
  )

# rename morador expense ==>>> CONFERIR EM RELAÇÃO A POF DE 2017
names(dados_morador)[1]= "id_unidade_consumo"

# set keys to merge
dados_morador <- dados_morador %>% mutate(id_unidade_consumo = as.character(id_unidade_consumo))
hh_consumption <- hh_consumption %>% mutate(id_unidade_consumo = as.character(id_unidade_consumo))

# consumption data
data_consumption= dados_morador %>% left_join(hh_consumption, by= "id_unidade_consumo")

# set average hh consumption
data_consumption$consumo_medio_anual_def= data_consumption$consumo_anual_def_domicilio/data_consumption$obs
data_consumption$consumo_medio_anual_def_robust= data_consumption$consumo_anual_def_domicilio/sqrt(data_consumption$obs)

# share consumption (annual basis)
data_consumption$share_full_income= data_consumption$consumo_medio_anual_def/ data_consumption$renda_disponivel_per_capita

# drops only (non relevant amount observations)
data_consumption <- data_consumption %>%  drop_na()
data_consumption <- data_consumption %>% filter(is.finite(share_full_income))

# test consistency
summary(data_consumption)

head(data_consumption[c("consumo_anual_def_domicilio", "renda_disponivel_per_capita")])
sum(data_consumption$share_full_income * (data_consumption$peso_final/sum(data_consumption$peso_final)) )


# clean memory
# remove(data_expense, hh_consumption)


# save to folder
write.csv2(
  data_consumption,
  file = paste0("output/dados_processados/", year, "/main_moments/data_consumption.csv"),
  row.names = FALSE
)



# Leisure data #################################################################

# set folder to pnad
file_leisure= paste0('/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/output/dados_processados/', year, '/PNAD/pnad_ind.csv')

# upload pnad
leisure_data= read.csv(file_leisure, sep= ";")

# set uf code
leisure_data$uf <- substr(leisure_data$hhid, 1, 2)

# keep main columns
leisure_data <- leisure_data[c("uf", "hhkey", "age", "indfreq", "ind1stjob", "ind2ndjob" , "ind3rdjob")]

# rename columns
names(leisure_data)= c("id_uf", "id_domicilio", "idade", "peso_pessoas", "horas_trabalho_principal", "horas_trabalho_secundario", "horas_trabalho_outros")

# compute leisure
leisure_data$leisure= (5840 - ((leisure_data$horas_trabalho_principal + leisure_data$horas_trabalho_secundario + leisure_data$horas_trabalho_outros) * 52)) / 5840

# add nr_moradores
leisure_data <- leisure_data %>%
  group_by(id_domicilio) %>%
  mutate(nr_moradores = n()) %>%
  ungroup()

# save to folder
write.csv2(
  leisure_data,
  file = paste0("output/dados_processados/", year, "/main_moments/leisure_data.csv"),
  row.names = FALSE
)

# Replace for Br theta #############################################################

# set data for wages
dados_salario_real <- dados_salario_real %>% subset(dados_salario_real$`IDADE CALCULADA` >= 25 & dados_salario_real$`IDADE CALCULADA` <= 55)
dados_salario_real <- dados_salario_real %>%
  group_by(hhid) %>%
  summarise(
    peso_final = first(`FATOR DE EXPANSÃO2(DOMICÍLIO)`),
    renda_domicilio = first(`RENDA TOTAL MENSAL DA UC`),
    count = n()
  )
dados_salario_real$salario_médio= dados_salario_real$renda_domicilio/dados_salario_real$count

# compute real wage
real_wage_2002= sum(dados_salario_real$salario_médio * dados_salario_real$peso_final) / sum(dados_salario_real$peso_final)

# set real wage
# real_wage_2002 <- 582.3497 # ver o script "compute_real_wages" (usando dados da PNAD)

# set marginal tax rate
tau <- 0.275 # marginal tax rate

# subset data
leisure_25_to_55 <- leisure_data %>% subset(leisure_data$idade >= 25 & leisure_data$idade <= 55)

# compute average leisure
average_leisure <- sum(leisure_25_to_55$leisure * leisure_25_to_55$peso_pessoas) / sum(leisure_25_to_55$peso_pessoas)


# average consumption => unsing same bundle
## consumo_unico <- data_consumption %>% distinct(id_unidade_consumo, .keep_all = TRUE)
## average_consumption <- sum(consumo_unico$consumo_medio_anual_def * consumo_unico$peso_final) / sum(consumo_unico$peso_final)
## average_consumption <- average_consumption/12

# consumo_unico = data_expense_bkp (usando todas as despesas)
consumo_unico = data_expense_bkp
consumo_unico <- consumo_unico %>%
  group_by(id_unidade_consumo) %>%
  summarise(
    soma_despesa_anual = sum(despesa_anual_def, na.rm = TRUE),
    peso_final = first(peso_final)
  )
nr_moradores <- data_consumption[c("id_unidade_consumo", "obs")] %>% distinct(id_unidade_consumo, .keep_all = TRUE)
consumo_unico <- consumo_unico %>% left_join(nr_moradores, by = "id_unidade_consumo")
consumo_unico$consumo_pc = consumo_unico$soma_despesa_anual / consumo_unico$obs

# calcular consumo médio
average_consumption <- sum(consumo_unico$consumo_pc * consumo_unico$peso_final) / sum(consumo_unico$peso_final)
average_consumption <- average_consumption/12

# average consumption
## average_consumption <- sum(consumo_unico$consumo_medio_anual_def * consumo_unico$peso_final) / sum(consumo_unico$peso_final)
## average_consumption <- average_consumption/12

# will use for robust
theta_mg_tax = (real_wage_2002 * (1-tau) * ((1-average_leisure)**-epsilon)) / average_consumption

# theta   = 14.172748       # From Peter Klenow (no script available or found)  

# computing theta
theta = (real_wage_2002 * ((1-average_leisure)**-epsilon)) / average_consumption

# Share data (POF by uf) #######################################################

# set aggregated data
data_share <- data_consumption %>%
  group_by(sigla_uf) %>%
  summarise(
    consumo_medio_anual_def = weighted.mean(consumo_medio_anual_def, peso_final, na.rm = TRUE), # médio = per capita
    renda_disponivel_anual_pc = weighted.mean(renda_disponivel_per_capita, peso_final, na.rm = TRUE), # renda_disponivel_per_capita já em termos anuais.
#    renda_monetaria_anual_pc  = weighted.mean(renda_monetaria_per_capita_media * 12, peso_final, na.rm = TRUE),
    .groups = "drop"
  )


# data_share
# head(data_consumption)

# compute share
data_share$share_full_income_uf= data_share$consumo_medio_anual_def/data_share$renda_disponivel_anual_pc
## data_share$share_monetary_income_uf= data_share$consumo_medio_anual_def/data_share$renda_monetaria_anual_pc

# rename variables
data_share <- data_share %>%
  rename(
    uf                     = sigla_uf,
    cons_pc_anual          = consumo_medio_anual_def,
    renda_disp_pc_anual    = renda_disponivel_anual_pc,
#    renda_mon_pc_anual     = renda_monetaria_anual_pc,
    cons_share_total       = share_full_income_uf,
    # cons_share_monetary    = share_monetary_income_uf
  )

# save to folder
write.csv2(
  data_share,
  paste0("output/dados_processados/", year, "/main_moments/data_share.csv"),
  row.names = FALSE
)


# Macro data (IPEA) #############################################################

# upload file
ipea <- read_excel(paste0("input/ipea/", year, "/dados_ipea_", year, ".xlsx"))

ipea$pib_pc = (ipea$pib / ipea$pop) * 1000

# Other years for comparison
## ipea2002 <- read_excel("input/ipea/2002/dados_ipea_2002.xlsx")
## ipea2002$pib_pc = (ipea2002$pib / ipea2002$pop) * 1000
## ipea2008 <- read_excel("input/ipea/2008/dados_ipea_2008.xlsx")
## ipea2008$pib_pc = (ipea2008$pib / ipea2008$pop) * 1000


# Mortality rate (chunks interpolate - no need here) ###########################



# Compute Main Moments #########################################################

# i= 25
# remove(i)

# set uf (must vary together when loop)
for (i in seq_len(nrow(ipea)))
{
  
  # subset state
  uf_c  <- ipea$uf_code[i]
  uf_n <- ipea$uf_name[i]
  
  # --- seu código aqui ---
  print(paste("Rodando UF:", uf_n, "-", uf_c))

  # subset leisure data (uf)
  uf_pnad <- leisure_data %>% subset(leisure_data$id_uf == uf_c)
  
  # subset income per capita (uf) - IPEA
  uf_ipea <- ipea %>% subset(ipea$uf_name== uf_n)
  
  # subset aggregated share (uf) - POF aggregation
  uf_share <- data_share %>% subset(data_share$uf== uf_c)
  
  # extract leisure variables
  hhidL   <- uf_pnad$id_domicilio
  hhsizeL <- uf_pnad$nr_moradores
  ageL    <- uf_pnad$idade
  leisure <- uf_pnad$leisure
  weightL <- uf_pnad$peso_pessoas
  
  # subset consumption data (uf)
  uf_consumption <- data_consumption %>% subset(data_consumption$sigla_uf == uf_c)
  
  # extract consumption variables
  hhidC    <- uf_consumption$id_unidade_consumo
  hhsizeC  <- uf_consumption$obs
  ageC     <- uf_consumption$idade ## <<< ADICIONAR IDADE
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
  C_ref= as.numeric((data_share %>% dplyr::filter(uf == 35) %>% dplyr::select(cons_share_total)) * (ipea %>% dplyr::filter(uf_code == 35) %>% dplyr::select(pib_pc)))
  G_ref= as.numeric((ipea %>% dplyr::filter(uf_name== "SP") %>% dplyr::select(despesas_correntes)) / (ipea %>% dplyr::filter(uf_name== "SP") %>% dplyr::select(pop)))
  cbarRefYear= C_ref + G_ref
  consump= consump/cbarRefYear

  # upload uf mortality
  uf_mortality <- read_delim(
    paste0("/Users/thiagolobo/Documents/Academics/Academic Research/Welfare Convergence/output/dados_processados/", year, "/TabuaMortalidade/mortality_rate_", uf_n),
    delim = ";",
    locale = locale(decimal_mark = "."),
    show_col_types = FALSE
  )
  
  names(uf_mortality)[2]= "Survival.Rate"
  
  # set survival rate vector
  Sa <- uf_mortality$Survival.Rate
  Sa <- c(Sa, rep(0, max(0, 100 - length(Sa))))[1:100]
  
  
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
  write_csv(uf_data_mainmoments, paste0("output/main_moments/full_income/", year, "/main_moments_", uf_c, ".csv") )
}
  
# End ##########################################################################
