import random

from src.strategies.maxsat_strategy import MaxSatStrategy


class GeneticAlgorithmStrategy(MaxSatStrategy):
    """
    Solves the MaxSAT problem with a Genetic Algorithm and uniform crossover.
    """

    def __init__(
        self,
        maxsat,
        population_size=100,
        max_generations=1_000,
        mutation_rate=0.01,
        max_evaluations=10_000_000,
        tournament_size=3,
        seed=None,
    ):
        """
        :param maxsat: MaxSAT problem to solve
        :param population_size: Number of solutions kept in each generation
        :param max_generations: Maximum number of generations to create
        :param mutation_rate: Probability of flipping each variable in a child
        :param max_evaluations: Maximum number of objective function evaluations
        :param tournament_size: Number of solutions compared during parent selection
        :param seed: Optional seed for reproducible random choices
        """
        if population_size <= 0 or max_generations < 0 or max_evaluations <= 0:
            raise ValueError("Population and evaluation limits must be positive, and generations cannot be negative.")
        if not 0 <= mutation_rate <= 1:
            raise ValueError("Mutation rate must be between zero and one.")
        if tournament_size <= 0:
            raise ValueError("Tournament size must be greater than zero.")

        self.maxsat = maxsat
        self.population_size = population_size
        self.max_generations = max_generations
        self.mutation_rate = mutation_rate
        self.max_evaluations = max_evaluations
        self.tournament_size = tournament_size
        self.random = random.Random(seed)

    def solve(self, max_sat):
        """
        Runs the Genetic Algorithm.

        :param max_sat: MaxSAT problem to solve
        :return: Best number of True clauses, the hypotheses that achieve it and the number of evaluations
        """
        number_variables = max_sat.information[2]
        optimum = max_sat.information[3]
        number_of_evaluations = 0
        best_result = -1
        best_hypotheses = []
        best_variables = None

        # Step 1: Create a random initial population of Boolean assignments.
        population = [
            tuple(self.random.random() < 0.5 for _ in range(number_variables))
            for _ in range(min(self.population_size, self.max_evaluations))
        ]

        # Step 2: Evaluate every initial solution and remember the best assignments found.
        evaluated_population = []
        for individual in population:
            max_sat.variables = list(individual)
            result = max_sat.calculate_clauses(0)
            number_of_evaluations += 1
            evaluated_population.append((individual, result))
            best_result, best_hypotheses, best_variables = self.update_best(
                max_sat, result, best_result, best_hypotheses, best_variables
            )
            if best_result >= optimum:
                break

        # Step 3: Repeat selection and reproduction until a stopping condition is reached.
        generation = 0
        while (
            generation < self.max_generations
            and number_of_evaluations < self.max_evaluations
            and best_result < optimum
            and number_variables > 0
        ):
            # Step 4: Keep the strongest solution unchanged when the population has room for offspring.
            evaluated_population.sort(key=lambda individual: individual[1], reverse=True)
            next_population = [evaluated_population[0]] if self.population_size > 1 else []

            # Step 5: Select parents with tournaments, then create children by uniform crossover.
            while (
                len(next_population) < self.population_size
                and number_of_evaluations < self.max_evaluations
                and best_result < optimum
            ):
                first_parent = self.select_parent(evaluated_population)
                second_parent = self.select_parent(evaluated_population)
                child = self.uniform_crossover(first_parent, second_parent)

                # Step 6: Mutate each child variable independently to maintain population diversity.
                child = self.mutate(child)

                # Step 7: Evaluate the child and update the best result if it improves the search.
                max_sat.variables = list(child)
                result = max_sat.calculate_clauses(0)
                number_of_evaluations += 1
                next_population.append((child, result))
                best_result, best_hypotheses, best_variables = self.update_best(
                    max_sat, result, best_result, best_hypotheses, best_variables
                )

            # Step 8: Replace the old population with its children and begin the next generation.
            evaluated_population = next_population
            generation += 1

        # Step 9: Leave the best assignment found in the MaxSAT problem before returning.
        max_sat.variables = list(best_variables)
        return best_result, best_hypotheses, number_of_evaluations

    def select_parent(self, population):
        """
        Selects the best individual from a randomly chosen tournament.
        :param population: Current population and their objective values
        :return: Selected parent assignment
        """
        tournament = self.random.sample(population, min(self.tournament_size, len(population)))
        return max(tournament, key=lambda individual: individual[1])[0]

    def uniform_crossover(self, first_parent, second_parent):
        """
        Builds a child by independently choosing each variable from either parent.
        :param first_parent: First parent assignment
        :param second_parent: Second parent assignment
        :return: Child assignment
        """
        return tuple(
            first_parent[index] if self.random.random() < 0.5 else second_parent[index]
            for index in range(len(first_parent))
        )

    def mutate(self, individual):
        """
        Flips each variable with the configured mutation probability.
        :param individual: Child assignment to mutate
        :return: Mutated assignment
        """
        return tuple(
            not value if self.random.random() < self.mutation_rate else value
            for value in individual
        )

    @staticmethod
    def update_best(max_sat, result, best_result, best_hypotheses, best_variables):
        """
        Stores a new best assignment or another assignment tied for the best result.
        :param max_sat: MaxSAT problem containing the evaluated assignment
        :param result: Objective value of the evaluated assignment
        :param best_result: Best objective value found so far
        :param best_hypotheses: Distinct hypotheses that achieve the best value
        :param best_variables: Assignment that achieves the best value
        :return: Updated best result, hypotheses and assignment
        """
        hypothesis = max_sat.current_hypothesis_to_string()
        if result > best_result:
            return result, [hypothesis], max_sat.variables.copy()
        if result == best_result and hypothesis not in best_hypotheses:
            best_hypotheses.append(hypothesis)
        return best_result, best_hypotheses, best_variables
