import subprocess
import sys
import time

def generate_data():
    print("generating your database...")
    time.sleep(1)
    print("adding test information...\n")
    subprocess.run([sys.executable, "src/generate_data.py"])
    print("\nlocal database is ready for use.")

def main():
    print("\nchoose an analysis tool:")
    print("1. iqr (outliers + aov) ")
    print("2. retention rate (cohort) ")
    print("3. saas layer (arpu, ltv, churn rate) ")
    print("4. statistic hypothesis a/b testing (z-test, u-test) ")
    print("5. bayesian a/b testing (business logic instead of p-value) ")
    print("6. exit ")
    
    choice = input("\nyout choice: ").strip()

    match choice:
        case "1":
            print("\nexecuting iqr.py...")
            subprocess.run([sys.executable, "analytics/iqr.py"])
        case "2":
            print("\nexecuting retention_rate.py...")
            subprocess.run([sys.executable, "analytics/retention_rate.py"])
        case "3":
            print("\nexecuting saas_layer.py...")
            subprocess.run([sys.executable, "analytics/saas_layer.py"])
        case "4":
                print("\nexecuting hypothesis_testing.py...")
                subprocess.run([sys.executable, "analytics/hypothesis_testing.py"])
        case "5":
                print("\nexecuting bayesian_testing.py...")
                subprocess.run([sys.executable, "analytics/bayesian_testing.py"])        
        case "6":
            print("\nexiting...")
            sys.exit()
        case _:
            print("\nincorrect choice! try again.")

if __name__ == "__main__":
    generate_data()
    main()
