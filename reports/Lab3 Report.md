# Lab 3 - Metaheuristics (2026/2027)
## Introduction - The Problem
The objective of these laboratories was to implement and compare different
metaheuristics to solve instances of the MAXSAT problem.

The MAXSAT problem, or Maximum Satisfiability Problem, consists of maximizing
the number of clauses that satisfy a logical formula by finding
a combination of binary values for variables.

The instances used for testing were provided in the DIMACS format, 
which is a standard format for representing Boolean satisfiability problems. 
The DIMACS format allows for a consistent representation of problem instances, 
making it easier to compare the performance of different algorithms.

## Lab 1 - Recap

In the first laboratory, we implemented and tested the brute-force algorithm.
Given the calculated times that this algorithm would take to solve even small instances as small as
100 variables(it would take around **1,40 * 10^19 decades**), we concluded that we needed to implement *metaheuristics* to solve larger instances.

**Metaheuristics** are designed to find near-optimal solutions for difficult optimization problems
like MAXSAT. *Metaheuristics* are made for solving almost all types of problems, meanwhile
*heuristics* are problem-specific optimizations.

## Lab 2 - Recap

In the second laboratory, we implemented and tested the following metaheuristics and their viewed results:
- **Next-Ascent Hillclimbing (NAHC)**: It was the fastest algorithm, but it had
in general the worst results;

- **Variable Neighbourhood Ascent (VNA)**: It was the best algorithm in terms of cost/quality
of the solution.

- **Multistart Next-Ascent Hillclimbing (MNAHC)**: This algorithm can get to the solutions faster
on smaller isntances, but given the random starts, it can get stuck in local optima on larger instances.

- **Multistart Variable Neighbourhood Ascent (MVNA)**: This algorthim as the same pros and cons
as the MNAHC, but it got the best average results of instances with 1000 variables.

## Lab 3 - Choosing New Metaheuristics

In this laboratory, we chose the following metaheuristics to implement and test:

- **Simulated Annealing (SA)**: This algorithm is a multi-state metaheuristic
that allows for a more diverse search of the solution space, allowing it to escape local optima.

- **Genetic Uniform Crossover Algorithm (GA)**: This algorithm is a multi-state metaheuristic 
that uses a population of solutions and applies genetic operators such as 
selection, crossover, and mutation to evolve the population over generations, 
allowing it to explore a wide range of solutions and potentially find better ones.


Para instancias de 20 variaveis:
o simulated annealing foi mais consistente. 
o genetic algorithm tambem obteve bons resultados
mas ao custo da grande variancia de iterações feitas. Isto
torna o no 2º pior algoritmo em termos de 
solução(atras do next ascent hillclimbing) e 
variancia de instancias realizadas.

Para instancias de 100 variaveis:
O simulated annealing e o genetic algoritm tiveram par a par
em termos de solução, mas o genetic continuou a ter mais variancia de iterações feitas.
Comparando aos algoritmos antigos o unico que se 
manteve competitivo e melhor nalgums casos foi o 
Multistart Variable Neighbourhood Ascent (MVNA).


para instancias de 250 variaveis:
O simulated annealing turnou-se no melhor algoritmo em termos de solução e
segundo melhor em termos de iterações feitas(o que tem menos iteraçoes
continua a ser o next ascent hillclimbing).
O genetic algorimo tambem ultrapassou o
multistart variable neighbourhood ascent em termos de solução. Mas ainda
ficou atras do simulated annealing. 
Também é de notar que o simulated annealing e o genetic algorithm
tiveram em media a mesma variancia de qualidade de solução
ou seja parece que o simulated annealing é menos variante em pequenas
isntancias e o genetic algorithm é menos variante em grandes instancias.

É de notar também que a partir das instancias de 100 variaveis até as de 250
o simulated annealing e o genetic algorithm, estiveram respectivamente em 2 e 3
lugar quanto ao numero de iterações feitas, ficando o next ascent hillclimbing em 1º lugar.
