
from pathlib import Path


class FileManager:
    def __init__(self):
        pass

    def get_info(self, file_name):
        """
        Extracts and formats the data from any file of the same format as the DIMACS cnf format.
        """
        information = []
        clauses = [[]]

        file_path = Path(file_name)
        if not file_path.is_absolute():
            repository_root = Path(__file__).resolve().parent.parent
            candidate = repository_root / file_path
            if candidate.is_file():
                file_path = candidate

        with file_path.open(mode="r+") as file:
            for line in file:
                if line.startswith("c"):
                    pass
                elif line.startswith("p"):
                    information = line.split()
                elif not line.startswith("%"):
                    clauses += line.split("0\n")

        formatted_information = information
        formatted_information[2] = int(formatted_information[2])
        formatted_information[3] = int(formatted_information[3])

        formatted_clauses = clauses[1::2]
        formatted_clauses = [[int(x) for x in s.split()] for s in formatted_clauses]
        formatted_clauses.pop(len(formatted_clauses) - 1)
        formatted_clauses.pop(len(formatted_clauses) - 1)

        return formatted_information, formatted_clauses
