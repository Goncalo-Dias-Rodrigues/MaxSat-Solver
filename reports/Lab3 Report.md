# Lab 3 - Metaheuristics (2026/2027)
## Introduction - The Problem

* **Contexto e objetivos:** apresentar o propósito do trabalho — avaliar e comparar o desempenho de duas novas metaheurísticas (incluindo pelo menos um método multi-estado) face aos algoritmos desenvolvidos no trabalho anterior nas mesmas instâncias de **MAXSAT**.










* **Definição do problema MAXSAT:** descrever variáveis booleanas, literais, cláusulas e a função objetivo (maximizar o número ou peso de cláusulas satisfeitas / minimizar cláusulas não satisfeitas), bem como as características da paisagem de aptidão (*fitness landscape*).












* **Instâncias DIMACS:** identificar as instâncias utilizadas no trabalho anterior e resumir as suas propriedades (número de variáveis, número de cláusulas e tipologia).













# Estrutura do Relatório — *Problem Assignment 3* (Metaheuristics, 2026/2027)

Este documento apresenta uma proposta de estrutura em Markdown para o **`Report.pdf`** (limite máximo de **10 páginas**), alinhada com os requisitos do enunciado.

---

## Distribuição sugerida de páginas (máx. 10 páginas)

| Secção | Conteúdo principal | Páginas sugeridas |
| :--- | :--- | :--- |
| **1. Introdução e problema MAXSAT** | Enquadramento, definição formal de MAXSAT, resumo das instâncias DIMACS e objetivos do estudo. | ~1,0 pág. |
| **2. Algoritmos e parametrização** | Revisão da *baseline* (NAHC, VNA e versões *multistart*), descrição de **2 novas metaheurísticas** (pelo menos **1 multi-estado**) e afinação de parâmetros. | ~2,0 – 2,5 págs. |
| **3. Metodologia experimental** | Orçamento de **~10 milhões de avaliações** por execução, **30 execuções independentes** com sementes distintas, métricas e análise estatística. | ~1,0 pág. |
| **4. Resultados e análise comparativa** | Efeito dos parâmetros, comparação por instância DIMACS, convergência e discussão crítica dos resultados. | ~4,0 – 4,5 págs. |
| **5. Conclusões** | Síntese das conclusões, limitações e trabalho futuro. | ~0,5 – 1,0 pág. |

---

## 1. Introdução e problema MAXSAT


---

## 2. Algoritmos e parametrização

* **Algoritmos de referência (*baseline*):** resumir sucintamente o *Next-Ascent Hillclimbing* (NAHC), o *Variable Neighbourhood Ascent* (VNA) e respetivas variantes *multistart*, indicando a configuração adotada.
* **Novas metaheurísticas (2 algoritmos):**
  * Indicar explicitamente qual (ou quais) constituem a abordagem **multi-estado** (ex.: *Simulated Annealing*, *Tabu Search*, *Iterated Local Search*, *Genetic Algorithm* / *Memetic Algorithm*, etc., de acordo com a matéria lecionada).
  * Detalhar representação da solução, função objetivo, operadores de vizinhança/variação, critérios de aceitação ou seleção e mecanismos de diversificação/intensificação.
* **Afinação de parâmetros (*parameter tuning*):** explicar os hiperparâmetros relevantes de cada algoritmo, como foram testadas diferentes configurações e o impacto da parametrização no desempenho.

---

## 3. Metodologia experimental

* **Orçamento de avaliações:** garantir que cada execução independente utiliza aproximadamente **10 milhões de avaliações** da função objetivo (explicar claramente como são contabilizadas).
* **Execuções independentes:** realizar **30 execuções independentes** por algoritmo e configuração de parâmetros, com sementes aleatórias distintas.
* **Métricas e testes estatísticos:** definir as métricas de avaliação (ex.: melhor resultado, média, desvio padrão, mediana/IQR, *gap* face à melhor solução obtida) e, se aplicável, testes estatísticos não paramétricos (ex.: *Wilcoxon* ou *Friedman*).

---

## 4. Resultados e análise comparativa

* **Sensibilidade aos parâmetros:** apresentar tabelas ou gráficos mostrando como diferentes valores de parâmetros afetam a qualidade das soluções e a convergência.
* **Comparação entre algoritmos:** comparar os métodos *baseline* e as duas novas metaheurísticas em cada instância DIMACS, evidenciando pontos fortes e fracos.
* **Discussão crítica:** analisar *trade-offs* entre exploração e intensificação, capacidade de escapar a ótimos locais e eficiência por avaliação da função objetivo.

---

## 5. Conclusões

* **Principais conclusões:** resumir qual o algoritmo e configuração com melhor desempenho global e em que cenários cada método se destaca.
* **Limitações e trabalho futuro:** apontar restrições observadas (ex.: sensibilidade a parâmetros, variabilidade entre instâncias) e possíveis extensões.

---

## Checklist final de submissão

* [ ] Ficheiro nomeado exatamente **`Report.pdf`** com **no máximo 10 páginas**.
* [ ] Arquivo **ZIP** contendo o **código-fonte** e o **`Report.pdf`** submetido em `https://tutoria.ualg.pt/2026/` até **05/12/2026 às 23:59** (não são aceites submissões por e-mail).
* [ ] Preparação para a discussão individual obrigatória nas datas previstas (**10/12**, **15/12** e **17/12**).