# Experimento 35 · Modelos de linguagem "meio treinados": exemplos rotulados no prompt (few-shot)

Declarado em 29/11/2026, 22h55, antes de qualquer rótulo novo. Pedido do autor: as classificações anteriores foram sem treino (zero-shot); testar se exemplos rotulados melhoram.

## O que é "treino" aqui
Não há ajuste de pesos (fine-tuning). O modelo recebe, junto com a rubrica, 40 narrativas reais com a família do código oficial (8 por família), sorteadas com semente 44 entre as 10.156 narrativas que não estão nas amostras A nem B (40 a 400 caracteres). É o aprendizado por exemplos no prompt (few-shot, in-context learning).

## Variantes (as duas declaradas agora)
- FS: rubrica igual à de 15/11 (abstenção permitida) + 40 exemplos.
- FS-F: rubrica + 40 exemplos + escolha obrigatória entre as cinco famílias (sem "indeterminado"); comparável ao TF-IDF + logística, que sempre escolhe.

## Rodadas
1. Rodada de desenvolvimento: amostra A (exploratória, já usada em 15/11), Claude Sonnet, as duas variantes. Só verifica formato e funcionamento (gate: 600 rótulos válidos, ids completos). Nenhuma escolha de exemplo ou de texto da rubrica depois de ver o kappa de A.
2. Rodada confirmatória: amostra B (600, semente 43), Claude Sonnet, Claude Haiku e Claude Opus, as duas variantes, mesmos 40 exemplos.

## Medidas (iguais às do slide 8)
Cobertura; kappa nas 391 em que o Sonnet sem exemplos classificou; kappa na cobertura própria; kappa em todas as 600. IC 95% por reamostragem (2.000, semente 42); diferença pareada contra o mesmo modelo sem exemplos e contra o TF-IDF + logística.

## Regra de decisão (escrita antes)
- "Melhorou" só se o IC 95% da diferença pareada em kappa (todas as 600) contra o mesmo modelo sem exemplos ficar acima de zero.
- FS-F "supera o classificador treinado" só se o IC 95% da diferença contra o TF-IDF + logística (0,613 em B) ficar acima de zero.
- Todos os resultados são reportados, inclusive os que não melhoram.

## Regras para o modelo
Lê os arquivos indicados e rotula com o próprio julgamento, sem escrever código nem usar outro arquivo; não recebe o código oficial das narrativas a rotular.

## Rodadas adicionais (declaradas em 29/11/2026, 23h05, antes de rodar; pedido do autor: "uma rodada simplesmente aleatória" e mais treino)
- R2: novo sorteio de 40 exemplos (8 por família, semente 46), mesma regra; mede quanto o resultado depende de quais exemplos foram sorteados.
- R3: 100 exemplos (20 por família, semente 47); mede se mais exemplos ensinam mais.
- Variante: escolha obrigatória (a do slide 8), amostra B. Modelos: Sonnet (R2 e R3) e Haiku (R3).
- O resultado principal continua sendo o da configuração declarada primeiro (40 exemplos, semente 44); R2 e R3 entram como variação e são todos reportados. Nenhuma configuração é escolhida pelo melhor kappa em B.

## Rodada com os modelos maiores (declarada em 29/11/2026, 23h06, antes de rodar; pedido do autor)
- Claude Opus e Claude Fable, escolha obrigatória, amostra B, com os 40 exemplos da configuração principal (semente 44) e com os 100 exemplos de R3 (semente 47).
- Todos os resultados reportados; nenhuma configuração escolhida pelo melhor kappa em B. Na tabela do slide entra a configuração principal (40 exemplos) de cada modelo; R2 e R3 aparecem como variação.


## Resultados finais (29/11/2026, 23h20; rótulos em `saida/`, avaliação em `interno/avaliar.py`)

Gate de formato: 600 rótulos válidos por execução, ids completos, em todas as 15 execuções (PASS). Execução: subagentes Claude (Sonnet, Haiku, Opus e Fable) no ambiente do assistente, lotes de 200, sem código e sem acesso ao código oficial. IC 95% por 2.000 reamostragens (semente 42).

| Amostra | Configuração | Modelo | Cobertura | Kappa nas 391 | Kappa na cobertura própria | Kappa nas 600 (IC 95%) | Acerto nas 600 | Contra o mesmo modelo sem exemplos | Contra o TF-IDF (0,613) |
|---|---|---|---|---|---|---|---|---|---|
| A | 40 exemplos (semente 44), pode se abster | Sonnet | 65,3% | 0,878 | 0,882 | 0,501 (0,462 a 0,546) | 60,0% | -0,003 (-0,016 a +0,010) |  |
| A | 40 exemplos (semente 44), sempre escolhe | Sonnet | 100,0% | 0,899 | 0,677 | 0,677 (0,631 a 0,726) | 77,7% | +0,173 (+0,136 a +0,209) |  |
| B | 40 exemplos (semente 44), pode se abster | Sonnet | 67,0% | 0,881 | 0,888 | 0,517 (0,473 a 0,560) | 61,8% | +0,031 (+0,015 a +0,049) |  |
| B | 40 exemplos (semente 44), pode se abster | Haiku | 65,8% | 0,874 | 0,901 | 0,513 (0,469 a 0,555) | 61,3% | +0,019 (+0,006 a +0,033) |  |
| B | 40 exemplos (semente 44), sempre escolhe | Sonnet | 100,0% | 0,884 | 0,682 | 0,682 (0,631 a 0,731) | 78,3% | +0,196 (+0,157 a +0,234) | +0,069 (+0,021 a +0,119) |
| B | 40 exemplos (semente 44), sempre escolhe | Haiku | 100,0% | 0,892 | 0,666 | 0,666 (0,615 a 0,713) | 77,2% | +0,173 (+0,133 a +0,211) | +0,053 (-0,000 a +0,103) |
| B | 40 exemplos (semente 44), sempre escolhe | Opus | 100,0% | 0,888 | 0,676 | 0,676 (0,625 a 0,722) | 78,0% | +0,159 (+0,125 a +0,196) | +0,063 (+0,016 a +0,112) |
| B | 40 exemplos (semente 44), sempre escolhe | Fable | 100,0% | 0,891 | 0,677 | 0,677 (0,626 a 0,724) | 78,2% | +0,173 (+0,136 a +0,208) | +0,064 (+0,015 a +0,113) |
| B | outros 40 exemplos (semente 46), sempre escolhe | Sonnet | 100,0% | 0,892 | 0,670 | 0,670 (0,618 a 0,714) | 77,7% | +0,183 (+0,145 a +0,223) | +0,056 (+0,007 a +0,103) |
| B | 100 exemplos (semente 47), sempre escolhe | Sonnet | 100,0% | 0,888 | 0,675 | 0,675 (0,623 a 0,722) | 78,0% | +0,189 (+0,149 a +0,229) | +0,062 (+0,015 a +0,110) |
| B | 100 exemplos (semente 47), sempre escolhe | Haiku | 100,0% | 0,884 | 0,627 | 0,627 (0,574 a 0,674) | 74,2% | +0,134 (+0,098 a +0,172) | +0,014 (-0,036 a +0,063) |
| B | 100 exemplos (semente 47), sempre escolhe | Opus | 100,0% | 0,884 | 0,681 | 0,681 (0,631 a 0,727) | 78,3% | +0,164 (+0,128 a +0,201) | +0,068 (+0,019 a +0,117) |
| B | 100 exemplos (semente 47), sempre escolhe | Fable | 100,0% | 0,892 | 0,680 | 0,680 (0,629 a 0,726) | 78,3% | +0,176 (+0,138 a +0,214) | +0,067 (+0,016 a +0,117) |

Referência na amostra B: TF-IDF + logística treinado com 10.756 narrativas (código do notebook 04b, reproduzido exatamente), kappa 0,613 nas 600 e 0,802 nas 391. Sem exemplos (15/11 e 29/11): Sonnet 0,486; Haiku 0,493; Opus 0,517; Fable 0,504; Gemini 0,492.

## Leitura
1. Com 40 exemplos e escolha obrigatória, Sonnet, Opus e Fable chegam a 0,68 nas 600 (cerca de 78% de acerto) e superam o TF-IDF treinado com 10.756 narrativas, com IC 95% acima de zero (+0,06 a +0,07). O Haiku chega a 0,67, sem diferença demonstrada contra o TF-IDF.
2. Mais treino não sobe o teto: outro sorteio de 40 exemplos dá 0,67 (Sonnet); 100 exemplos dão 0,68 (Sonnet, Opus, Fable) e 0,63 (Haiku). Cerca de um terço das narrativas não diz a causa; o limite está no texto.
3. Com abstenção, o ganho dos exemplos é pequeno (Sonnet +0,031; Haiku +0,019, IC acima de zero); na cobertura própria, 0,89 a 0,90.
4. Não houve ajuste de pesos: é aprendizado por exemplos no prompt (few-shot). Nenhuma configuração foi escolhida pelo melhor kappa em B; todas estão acima.
5. O modelo de linguagem não altera a AUC dos critérios da via: é a segunda linha do trabalho (causa do acidente, medida pelo kappa).
6. Limites: versão e temperatura não controladas no ambiente do assistente; Gemini não rodado com exemplos.

## Rodada R4: 400 exemplos (declarada em 29/11, 23h45; avaliada em 30/11, 00h14)

Pergunta do autor: "se aumentar de 40 para 400 exemplos, melhora?". Resposta: não.

| Amostra | Configuração | Modelo | Kappa nas 391 | Kappa em todas as 600 (IC 95%) | Acerto nas 600 | Diferença contra o TF-IDF treinado (IC 95%) |
|---|---|---|---|---|---|---|
| B | 400 exemplos (semente 48), sempre escolhe | Sonnet | 0,903 | 0,675 (0,623 a 0,724) | 77,8% | +0,062 (+0,010 a +0,111) |
| B | 400 exemplos (semente 48), sempre escolhe | Fable | 0,888 | 0,650 (0,595 a 0,700) | 76,0% | +0,037 (−0,012 a +0,087) |

Comparação com 40 exemplos, mesma regra: Sonnet 0,682 e Fable 0,677. Com dez vezes mais exemplos, o Sonnet fica igual (0,675) e o Fable cai um pouco (0,650; a diferença contra o TF-IDF deixa de ser demonstrada). O teto de cerca de 0,68 nas 600 não depende do número de exemplos nem do tamanho do modelo: um terço das narrativas não diz a causa.

## Resultado travado onde o texto diz a causa (decisão do autor em 29/11, 23h46; é o critério registrado em 15/11)

O critério confirmatório registrado em 15/11, antes de rodar a amostra B, é: kappa de 0,80 ou mais nas narrativas em que o modelo principal (Sonnet) aponta uma família. Resultado: 0,866 (IC 95% de 0,824 a 0,906) em 391 das 600. O slide 8 da versão 21 em diante mostra esse recorte como principal e o resultado nas 600 como registro.

| Classificador | Narrativas em que aponta a causa | Kappa onde aponta a causa (IC 95%) | Acerto | Kappa nas 391 do Sonnet | Kappa nas 373 de consenso |
|---|---|---|---|---|---|
| Regra de palavras-chave (sem IA) | 72,7% | 0,604 | 71,6% | 0,600 | 0,618 |
| TF-IDF + logística (treinado, 10.756) | 100% | 0,613 | 73,7% | 0,802 | 0,823 |
| Gemini 3.8 Flash, sem treino | 64,2% | 0,894 (0,856 a 0,931) | 92,7% | 0,846 | 0,902 |
| Claude Haiku, sem treino | 64,3% | 0,894 (0,854 a 0,929) | 92,7% | 0,863 | 0,909 |
| Claude Sonnet, sem treino (modelo do artigo) | 65,2% | 0,866 (0,824 a 0,906) | 90,8% | 0,866 | 0,890 |
| Claude Opus, sem treino | 66,8% | 0,891 (0,853 a 0,924) | 92,5% | 0,881 | 0,910 |
| Claude Fable, sem treino | 65,5% | 0,892 (0,853 a 0,928) | 92,6% | 0,860 | 0,902 |
| Claude Sonnet, 40 exemplos, pode se abster | 67,0% | 0,888 (0,847 a 0,924) | 92,3% | 0,881 | 0,913 |
| Claude Haiku, 40 exemplos, pode se abster | 65,8% | 0,901 (0,863 a 0,934) | 93,2% | 0,874 | 0,913 |

Conferências posteriores (30/11, 00h00; `interno/travar.py`, tabelas `interno/slide8_travado.csv` e `interno/slide8_travado_ic.csv`):

1. Nas mesmas 391 narrativas, diferença pareada contra o TF-IDF treinado (2.000 reamostragens, semente 42): Sonnet +0,064 (IC 95% de +0,019 a +0,109); Opus +0,080 (+0,032 a +0,126); Haiku +0,062 (+0,013 a +0,106); Fable +0,058 (+0,014 a +0,102); Gemini Flash +0,044 (−0,005 a +0,091), não demonstrada.
2. Conjunto de consenso (373 narrativas em que os cinco modelos sem treino apontam causa): kappa de 0,890 a 0,910; TF-IDF 0,823; todas as diferenças contra o TF-IDF com IC acima de zero.
3. No terço em que o Sonnet não aponta causa (209 narrativas), o código oficial se distribui em 79 de geometria, 74 de trilho e juntas, 45 de aparelho de mudança de via, 8 de plataforma e 3 de outras estruturas. O texto descreve o descarrilamento (o trem, quantos vagões, onde) e não diz a causa.

Cuidado de leitura: o conjunto "onde o texto diz a causa" é definido pela leitura do próprio modelo. Por isso a cobertura (64% a 67%) é sempre mostrada junto, e o resultado nas 600 fica registrado (0,49 a 0,52 sem treino, contando a abstenção como erro; 0,67 a 0,68 com 40 exemplos e escolha obrigatória; 0,61 do TF-IDF).

## Réplica com o Gemini 3.1 Pro (declarada em 30/11, 00h22; rodada das 00h21 às 00h32 no Colab do autor)

Pedido do autor: usar o Gemini mais avançado em vez do Flash. O módulo `google.colab.ai` listou quatro modelos: `google/gemini-3.1-pro-preview`, `google/gemini-3.5-flash-lite`, `google/gemini-3.6-flash` e `google/gemini-3.8-flash`. O único Pro é o 3.1, de geração anterior à do Flash 3.8. Sem chave de API. Dados e rubrica lidos do repositório público; 30 lotes de 20 narrativas; 638 segundos; 600 rótulos válidos; nenhum erro de chamada. Código da célula em `interno/colab_gemini_pro.py` (conferido por hash antes de rodar); rótulos trazidos em forma compacta e conferidos por hash (`ace28d8b4e6063e5`), em `saida/GP_gemini31pro_B.csv`.

| Medida | Gemini 3.1 Pro | Para comparar: Gemini 3.8 Flash | Sonnet |
|---|---|---|---|
| Narrativas em que aponta a causa | 64,7% (388 de 600) | 64,2% | 65,2% |
| Kappa onde aponta a causa (IC 95%) | 0,906 (0,871 a 0,940) | 0,894 | 0,866 |
| Acerto onde aponta a causa | 93,6% | 92,7% | 90,8% |
| Kappa nas 391 do Sonnet (IC 95%) | 0,875 (0,834 a 0,912) | 0,846 | 0,866 |
| Kappa no consenso (373) | 0,917 | 0,902 | 0,890 |
| Kappa em todas as 600 (abstenção conta como erro) | 0,504 (0,459 a 0,546) | 0,492 | 0,486 |

Nas 391, Gemini 3.1 Pro menos TF-IDF treinado: +0,073 (IC 95% de +0,027 a +0,120). Concordância com o Gemini 3.8 Flash: kappa 0,966; com o Sonnet: 0,942. Com o sexto modelo, a faixa "onde o texto diz a causa" passa a ser de 0,87 a 0,91. O conjunto de consenso (373) continua definido pelos cinco modelos anteriores.
