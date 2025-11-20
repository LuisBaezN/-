import sqlite3

import os
import platform

def clear_console():
    """
    Clear console screan.
    """
    command = 'cls' if platform.system().lower() == 'windows' else 'clear'
    os.system(command)


def create_hanzi_table():
    """
    Creates hanzi table.
    """
    clear_console()
    with sqlite3.connect("chinese_test.db") as db:
        cursor = db.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS hanzi (
                    hanzi VARCHAR(7) PRIMARY KEY,
                    pinyin TINYTEXT,
                    tone VARCHAR(7),
                    meaning TINYTEXT,
                    examples MEDIUMTEXT)
            ''')
        db.commit()
    print("> Hanzi table created!")

        
def create_tests():
    """
    Create tests table.
    """
    clear_console()
    with sqlite3.connect("chinese_test.db") as db:
        cursor = db.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tests (
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       hanzi VARCHAR(7) UNIQUE,
                       name VARCHAR(37),
                       solve_time FLOAT(2),
                       hanzi_perf BOOL,
                       pinyin_perf BOOL,
                       tone_perf BOOL,
                       test_date DATE)
        ''')
        db.commit()
    print("> Tests table created!")

def initialize():
    """
    Ask for wich table to create.
    """
    clear_console()
    opc = input("> Do you want to create the hanzi table? (y/n): ")

    if opc.lower().strip() == 'y':
        create_hanzi_table()
    
    opc = input("> Do you want to create the tests table? (y/n): ")

    if opc.lower().strip() == 'y':
        create_tests()
    
    print("> Initialization ended...")

def insert():
    """
    Insert new hanzis.
    """
    clear_console()
    num_attrib = 5
    with sqlite3.connect("chinese_test.db") as db:
        cursor = db.cursor()
        incorrecto = True
        while incorrecto:
            opc = input("> How many characters do you want to insert?: ")
            try:
                opc = int(opc)
                incorrecto = False
            except Exception:
                print(f"> Your response is not a number. This is your response: {opc}.\n> Try again")
        users = []
        for i in range(opc):
            clear_console()
            incorrecto = True
            while incorrecto:
                data = input(f"> Write hanzi No. {i+1} separated by SPACES. Meanings and examples must be separated by comma and no spaces.\n\n      Hanzi | Pinyin | Tone | Meanings | Examples\n >>> ")
                data = data.split()
                clear_console()
                print("      Hanzi | Pinyin | Tone | Meanings | Examples")
                opc = input(f"\n\n> Your hanzi is: {data}\n Is that correct? (y/n): ")
                if opc.lower().strip() == 'y':
                    if len(data) != num_attrib:
                        print("> Attribute number is incorrect. Try again...")
                    else:
                        incorrecto = False
            data = tuple(data)
            users.append(data)


        print("> Hanzis to insert:\n", users)
        cursor.executemany('''
            INSERT INTO hanzi (hanzi, pinyin, tone, meaning, examples)
                       VALUES (?, ?, ?, ?, ?)
        ''', users)
        db.commit()
    print("> Data inserted...")

if __name__ == "__main__":
    opc = input("> Do you want to initialize the database? (y/n): ")

    if opc.lower().strip() == 'y':
        initialize()
    
    clear_console()
    opc = input("> Do you want to add registers to the tables? (y/n): ")

    if opc.lower().strip() == 'y':
        insert()



    '''
    # FETCH ONE
    # add the reamining quote
    cursor.execute(''
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name='users'
    '')
    table_exists = cursor.fetchone() is not None

    # UPDATE DATA
    # add the remaining quote
    cursor.execute(''
        UPDATE users 
        SET age = ? 
        WHERE name = ?
    '', (31, 'Alice'))
    conn.commit()

    # DELETE
    cursor.execute('DELETE FROM users WHERE name = ?', ('Charlie',))
    conn.commit()
    '''