import subprocess
import sys

def generate_data():
    print("generating your database...")
    print("adding test information...")
    subprocess.run([sys.executable, "generate_data.py"])
    print("local database is ready for use.")

def main():
    print("choose an analysis tool:")
    print("1. iqr (outliers + aov) ")
    print("2. ")
    print("3.")
    
    choice = input("\nyout choice: ").strip()

    match choice:
        case "1":
            print("executing iqr.py...")
            subprocess.run([sys.executable, "iqr.py"])
        case "2":
            print("executing file2.py...")
            subprocess.run([sys.executable, "file2.py"])
        case "3":
            print("process ended.")
            sys.exit()
        case _:
            print("incorrect choice! try again.")

if __name__ == "__main__":
    generate_data()
    main()
