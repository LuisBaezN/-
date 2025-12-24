import sqlite3
import pandas as pd
import random
from modify_tabs import clear_console
from tabulate import tabulate
#import matplotlib.pyplot as plt
from timeit import default_timer as timer
from datetime import datetime

def evaluate(name: str, hanzis: pd.DataFrame, total_hanzis: int, sequence: list, study: bool = False) -> None:
    """
    Evaluate every hanzi and stores the performance in the database.

    args:
        name: Name of the person making the evaluation.
        hanzis: Dataframe of all hanzis.
        total_hanzis: Total number of hanzis.
        sequence: List of random hanzis.
        study: Changes the functio to study
    """
    right_hanzi = 0
    right_pinyin = 0
    right_tone = 0
    elements = 3
    list_wrong_ans = []
    answers = []
    date = datetime.now().date().isoformat()

    for i in range(total_hanzis):
        clear_console()
        wrong_ans = False
        incorrecto = True
        answer = []

        start_time = timer()
        while incorrecto:
            print("> Write your answer with NO SPACES and COMMA SEPARATED.")
            print("                         ---------     ---------------")
            rand_hanzi = hanzis.iloc[sequence[i]].meaning.split(",")[0].replace("_", " ")
            actual_hanzi = hanzis.iloc[sequence[i]].hanzi
            hint = hanzis.iloc[sequence[i]].examples.split(",")

            index = 0
            index = random.randint(0, len(hint) - 1)
            hint = hint[index]
            hint = hint.replace(actual_hanzi, "_")
            print("\n","="*56,  f"\n  Hint: {hint}\n", "="*56, "\n")

            ans = input(f" {" "*15} | Hanzi | Pinyin | Tones\n {rand_hanzi.title()}: ")
            ans = ans.split(",")
            if len(ans) != elements:
                print("\n> NOTICE: Verify your answer. It must contain the 3 parts separated by commas.\n")
            else:
                incorrecto = False
        end_time = timer()

        total_time = response_time(start=start_time, end=end_time)

        if ans[0] == hanzis.iloc[sequence[i]].hanzi:
            right_hanzi += 1
            hanzi_perf = True
        else:
            wrong_ans = True
            hanzi_perf = False
        if ans[1] == hanzis.iloc[sequence[i]].pinyin:
            right_pinyin += 1
            pinyin_perf = True
        else:
            wrong_ans = True
            pinyin_perf = False
        if ans[2] == hanzis.iloc[sequence[i]].tone:
            right_tone += 1
            tone_perf = True
        else:
            wrong_ans = True
            tone_perf = False
        
        if wrong_ans:
            list_wrong_ans.append(i)
            if study:
                print("> Right answer: \n", hanzis.iloc[sequence[i]])
                input("\n> Press enter to continue...")

        if study == False:
            answer.append(hanzis.iloc[sequence[i]].hanzi)
            answer.append(name)
            answer.append(total_time)
            answer.append(hanzi_perf)
            answer.append(pinyin_perf)
            answer.append(tone_perf)
            answer.append(date)

            answer = tuple(answer)
            answers.append(answer)
    
    clear_console()
    hanzi_score = (right_hanzi/total_hanzis)*100
    pinyin_score = (right_pinyin/total_hanzis)*100
    tone_score = (right_tone/total_hanzis)*100
    print(f"SCORE\n\nHanzi: {hanzi_score}\nPinyin: {pinyin_score}\nTones: {tone_score}")

    if len(list_wrong_ans) > 0:
        prev = pd.DataFrame()
        for i in list_wrong_ans:
            if prev.empty:
                prev = hanzis.iloc[sequence[i]].to_frame().T
            else:
                prev = pd.concat([prev, hanzis.iloc[sequence[i]].to_frame().T])
        
        print("\n","-"*37)
        print("> Wrong answers:\n")

        '''fig, ax =plt.subplots(figsize=(8,3))
        ax.axis("tight")
        ax.axis("off")

        table = ax.table(
            cellText=prev.values,
            colLabels=prev.columns,
            cellLoc="center",
            loc="center"
        )

        table.auto_set_font_size(False)
        table.set_fontsize(12)
        table.scale(1.2, 1.5)

        plt.show()'''

        print(tabulate(prev, tablefmt="github", headers=prev.columns))

    if study == False:
        with sqlite3.connect("chinese_test.db") as db:
            cursor = db.cursor()

            cursor.executemany("""
                INSERT INTO tests (hanzi, name, solve_time, hanzi_perf, pinyin_perf, tone_perf, test_date)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, answers)


def partial_exam(name:str, seq: list, size: int = 0, study: bool = False) -> None:
    """
    Make an examination of a custom number of chinese characters.

    args:
        name: Name of the person making the evaluation.
        seq: List of random hanzis.
        size: Total number of questions.
        stydy: Indicates if the test is an evaluation or a practice round.
    """
    clear_console()
    if size > 0:
        sequence = sized_random_sequence(boundaries=seq, size=size)
    else:
        size = seq[1] - seq[0]
        sequence = sized_random_sequence(boundaries=seq, size=size)
    
    with sqlite3.connect("chinese_test.db") as db:
        hanzis = pd.read_sql_query("SELECT * FROM hanzi", db)

    evaluate(name=name, hanzis=hanzis, total_hanzis=size, sequence=sequence, study=study)
    
def complete_exam(name: str) -> None:
    """
    Make an examination of all chinese characters.

    args:
        name: Name of the person making the evaluation.
    """
    with sqlite3.connect("chinese_test.db") as db:
        hanzis = pd.read_sql_query("SELECT * FROM hanzi", db)
        total_hanzis = pd.read_sql_query("SELECT COUNT(*) FROM hanzi", db)

    total_hanzis = int(total_hanzis.iloc[0])
    
    sequence = random_sequence(total_hanzis)
 
    evaluate(name=name, hanzis=hanzis, total_hanzis=total_hanzis, sequence=sequence)

def random_sequence(total: int) -> list:
    """
    Returns a list with a n unique random numbers.

    Args:
        total: Total number of random numbers to generate.

    Returns:
        list: List of random numbers.
    """
    sequence = []
    len_sequence = len(sequence)
    maxim = total - 1
    minim = 0
    while len_sequence < total:
        num = random.randint(minim, maxim)
        if num not in sequence:
            sequence.append(num)
            len_sequence = len(sequence)
            if num == minim:
                minim += 1
            elif num == maxim:
                maxim -= 1
    return sequence

def sized_random_sequence(boundaries: list, size: int) -> list:
    """
    Returns a list of n random numbers between bounduaries.

    Args:
        boundaries: A list with the bottom and upper boundaries.
        size: Number of random numbers to generate.

    Return:
        list: A list of random numbers.
    """
    sequence = []
    minim = boundaries[0]
    maxim = boundaries[1] - 1
    while size > 0:
        num = random.randint(minim, maxim)
        if num not in sequence:
            sequence.append(num)
            size -= 1
            if num == minim:
                minim += 1
            elif num == maxim:
                maxim -= 1            
    return sequence

def random_limits(size: int, maxim: int) -> list:
    """
    Returns two random numbers that have a diffetence determinated by the user.

    Args:
        size: Size between the minimun and maximum random numbers.
        maxim: Upper bound

    Returns:  
        list: A list of two random numbers (int)
    """
    incorrect = True
    diff = maxim - size
    min_rand = random.randint(0, maxim)
    while incorrect:
        if min_rand <= diff:
            max_rand = random.randint(min_rand, maxim)
            if max_rand >= min_rand + size:
                incorrect = False
        else:
            min_rand = random.randint(0, maxim)
    return [min_rand, max_rand]

def response_time(start: float, end: float) -> float:
    """Prints difference between start and end time.

    Args:
        start (float): Start time of computation (preferred in timeit format). 
        end (float): End time of computation.

    Returns:
        float: time between start and end in seconds (higher is longer).
    """
    total_time = end - start
    return total_time

def choose_hanzis() -> None:
    """
    Hanzi selector
    """
    with sqlite3.connect("chinese_test.db") as db:
        cursor = db.cursor()
        cursor.execute("SELECT COUNT(*) cnt FROM hanzi")
        row = cursor.fetchone()
        num_hanzi = row[0]
    print("> Number of hanzi available: ", num_hanzi)
    incorrect = True
    while incorrect:
        opc = input("> Do you want to pick a random hanzi list or a section hanzi list? (r/s): ")
        if opc.lower().strip() == "r":
            opc = input("> How many characters do you want to test?: ")
            opc = int(opc)
            boundaries = random_limits(size=opc, maxim=num_hanzi)
            return [boundaries, opc]
        elif opc == "s":
            opc = input("> Give me the min and max number in the sequence separetated by comma (in that order): ")
            opc = opc.split(",")
            opc = [int(opc[0]), int(opc[1])]
            return [opc, 0]
        else:
            print("\n> Invalid option. Try again... \n")

def get_name() -> None:
    """
    Get person name. 
    """
    clear_console()
    wait_ans = True
    while wait_ans:
        name = input("> Give me yor name: ")
        name = name.title().strip()
        affirm = input(f"> Your name is: {name}. \n\n Is that correct? (y/n): ")
        if affirm.lower().strip():
            wait_ans = False

if __name__ == "__main__":
    wait_ans = True
    while wait_ans:
        clear_console()
        print("> Choose a function")
        opc = input(" (P) Partial exam\n (C) Complete exam\n (S) Study  \n (E) Exit \n >>> ")
        opc = opc.lower().strip()

        if opc == "c":
            name = get_name()
            complete_exam(name=name)
            wait_ans = False
        elif opc == "p":
            name = get_name()
            seq, size = choose_hanzis()
            partial_exam(name=name, seq=seq, size=size)
            wait_ans = False
        elif opc == "s":
            clear_console()
            seq, size = choose_hanzis()
            partial_exam(name="NA", seq=seq, size=size, study=True)
            wait_ans = False
        elif opc == "e":
            wait_ans = False
        else:
            print(f"> Option “{opc}” doesn't exists.")

    