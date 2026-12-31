"""Challenge 1 · Know the database.

Run:  python -m challenges.challenge1_explore
When you have the answers, write them in answers.json.
"""
from lib.connection import query


def main() -> None:
    # Starting point: which tables exist.
    # print(query("select table_name from information_schema.tables where table_schema = 'public'"))
    print(query("select * from users")) 
    print(query("select distinct plan from users")) 

## NOTE: Hay un momento en el que cambia el formato de los mails de qaXX@reservia.test a customerXXXX@mail.example, 
# desde el inicio todos los planes parecen ser premium hasta que hay un cambio de formato de mail.

if __name__ == "__main__":
    main()
