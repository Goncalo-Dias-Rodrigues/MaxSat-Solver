import math
import random

from src.strategies.maxsat_strategy import MaxSatStrategy


class SimulatedAnnealingStrategy(MaxSatStrategy):
    """
    Solves the MaxSAT problem with Simulated Annealing.
    """

    def __init__(
        self,
        maxsat,
        initial_temperature=100.0,
        cooling_rate=0.95,
        minimum_temperature=0.1,
        iterations_per_temperature=100,
        max_evaluations=10_000_000,
        seed=None,
    ):
        """
        :param maxsat: MaxSAT problem to solve
        :param initial_temperature: Temperature at the start of the search
        :param cooling_rate: Multiplier applied to the temperature after each round
        :param minimum_temperature: Temperature at which the search stops
        :param iterations_per_temperature: Neighbours examined at each temperature
        :param max_evaluations: Maximum number of objective function evaluations
        :param seed: Optional seed for reproducible random choices
        """
        if initial_temperature <= 0 or minimum_temperature <= 0:
            raise ValueError("Temperatures must be greater than zero.")
        if initial_temperature <= minimum_temperature:
            raise ValueError("Initial temperature must be greater than minimum temperature.")
        if not 0 < cooling_rate < 1:
            raise ValueError("Cooling rate must be greater than zero and less than one.")
        if iterations_per_temperature <= 0 or max_evaluations <= 0:
            raise ValueError("Iteration and evaluation limits must be greater than zero.")

        self.maxsat = maxsat
        self.random = random.Random(seed)
        self.initial_temperature = initial_temperature
        self.cooling_rate = cooling_rate
        self.minimum_temperature = minimum_temperature
        self.iterations_per_temperature = iterations_per_temperature
        self.max_evaluations = max_evaluations

    def solve(self, max_sat):
        """
        Runs the Simulated Annealing search.

        :param max_sat: MaxSAT problem to solve
        :return: Best number of True clauses, the hypotheses that achieve it and the number of evaluations
        """
        number_variables = max_sat.information[2]
        optimum = max_sat.information[3]
        max_sat.variables = [self.random.random() < 0.5 for _ in range(number_variables)]

        current_result = max_sat.calculate_clauses(0)
        best_result = current_result
        best_hypotheses = [max_sat.current_hypothesis_to_string()]
        best_variables = max_sat.variables.copy()
        number_of_evaluations = 1
        temperature = self.initial_temperature

        while (
            temperature > self.minimum_temperature
            and number_of_evaluations < self.max_evaluations
            and best_result < optimum
            and number_variables > 0
        ):
            for _ in range(self.iterations_per_temperature):
                if number_of_evaluations >= self.max_evaluations or best_result >= optimum:
                    break

                index_to_change = self.random.randrange(number_variables)
                max_sat.variables[index_to_change] = not max_sat.variables[index_to_change]
                neighbour_result = max_sat.calculate_clauses(0)
                number_of_evaluations += 1

                if neighbour_result >= current_result:
                    accept_neighbour = True
                else:
                    probability = math.exp((neighbour_result - current_result) / temperature)
                    accept_neighbour = self.random.random() < probability

                if accept_neighbour:
                    current_result = neighbour_result
                else:
                    max_sat.variables[index_to_change] = not max_sat.variables[index_to_change]

                if neighbour_result > best_result:
                    best_result = neighbour_result
                    best_hypotheses = [max_sat.current_hypothesis_to_string()]
                    best_variables = max_sat.variables.copy()
                elif neighbour_result == best_result:
                    current_hypothesis = max_sat.current_hypothesis_to_string()
                    if current_hypothesis not in best_hypotheses:
                        best_hypotheses.append(current_hypothesis)

            temperature *= self.cooling_rate

        max_sat.variables = best_variables
        return best_result, best_hypotheses, number_of_evaluations