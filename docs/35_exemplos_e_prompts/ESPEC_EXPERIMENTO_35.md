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

## Rodada R4 (declarada em 29/11/2026, 23h45, antes de rodar; pedido do autor: "de 40 para 400")
- 400 exemplos (80 por família, semente 48, mesma regra de sorteio), escolha obrigatória, amostra B. Modelos: Claude Fable e Claude Sonnet.
- Pergunta: dez vezes mais exemplos sobem o kappa nas 600? Resultado reportado qualquer que seja; a configuração principal continua a de 40 exemplos.

## Registro de 30/11/2026, 00h14
- R4 avaliada (`interno/avaliar.py`, com "R4" acrescentado às listas de configurações): Sonnet 0,675 e Fable 0,650 nas 600; não sobe em relação aos 40 exemplos.
- Análises posteriores, não declaradas antes e marcadas como tal no relatório: diferença pareada contra o TF-IDF nas 391 narrativas do Sonnet e no conjunto de consenso (373), em `interno/travar.py`.

## Réplica com o Gemini mais avançado (declarada em 30/11/2026, 00h22, antes de rodar; pedido do autor em 29/11, 23h39: "no Gemini não uso Flash; o Pro")
- Onde: Colab do autor, módulo `google.colab.ai`, sem chave de API (o assistente não digita chaves). Modelo: o Gemini Pro mais avançado que `ai.list_models()` listar; se não houver modelo Pro na lista, a réplica não é feita e isso é relatado.
- Dados e rubrica: os mesmos, lidos do repositório público (amostra B em `data/processed/04b_llm_rotulos_fra.csv`, narrativas em `fra_desc_via_2006_2026.csv`, rubrica em `docs/04_RUBRICA_FRA.md`, idêntica a `exp35/RUBRICA.md`). O modelo recebe só o identificador e a narrativa; nunca o código oficial.
- Sem exemplos (como o Gemini Flash de 15/11), lotes de 20, uma chamada por lote, até 3 tentativas por lote.
- Medidas: cobertura, kappa na cobertura própria, nas 391 do Sonnet e nas 600; IC por reamostragem como nas demais.
- Limite de tempo: 15 minutos de tentativa. Resultado relatado qualquer que seja. Só entra no slide 8 se a rodada terminar completa (600 rótulos válidos); senão fica registrado como não concluída.
