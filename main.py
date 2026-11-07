import subprocess
import sys
import time

def generate_data():
    print("generating your database...")
    time.sleep(1)
    print("adding test information...\n")
    subprocess.run([sys.executable, "generate_data.py"])
    print("\nlocal database is ready for use.")

def main():
    print("\nchoose an analysis tool:")
    print("1. iqr (outliers + aov) ")
    print("2. retention rate (cohort) ")
    print("3.")
    
    choice = input("\nyout choice: ").strip()

    match choice:
        case "1":
            print("\nexecuting iqr.py...")
            subprocess.run([sys.executable, "analytics/iqr.py"])
        case "2":
            print("\nexecuting retention_rate.py...")
            subprocess.run([sys.executable, "analytics/retention_rate.py"])
        case "3":
            print("process ended.")
            sys.exit()
        case _:
            print("incorrect choice! try again.")

if __name__ == "__main__":
    generate_data()
    main()
