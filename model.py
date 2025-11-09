import sys
import subprocess
import json

def input_guide():
    print("="*10)
    print("input:")
    print("123 --> return estimate")
    print("model --> current linear regression model")
    print("train --> train linear model and update theta0 & theta1")
    print("help --> view input examples again")
    print("exit --> leave the program")
    print("="*10)

def linear_model(tmpTheta0 = 0, tmpTheta1 = 0, mileage = 0):
    return tmpTheta0+tmpTheta1*mileage

if __name__ == "__main__":
    if len(sys.argv) != 1:
        print("Usage: python model.py")
        sys.exit(1)

    print(f'Hello\nA quick guide for the program')
    input_guide()

    # initialize
    theta0 = 0
    theta1 = 0
    max_training_mileage = 0
    trained = False
    try:
        with open('model_params.json', 'r') as f:
            params = json.load(f)
            theta0 = params['theta0']
            theta1 = params['theta1']
            max_training_mileage = params.get('max_mileage', None)
            print(f"Loaded saved model: θ₀={theta0:.6f}, θ₁={theta1:.6f}")
    except FileNotFoundError:
        print("No saved model found. Using default θ₀=0, θ₁=0")

    try:
        while True:
            response = input("Please input a mileage: ")
            if response.lower() == "exit":
                break
            if response.lower() == "help":
                input_guide()
                continue
            if response.lower() == "model":
                print(f'estimatePrice(milage): {theta0} + {theta1}*milage\n')
                continue
            if response.lower() == "train":
                result = subprocess.run(
                    ["python3", "train.py", "data.csv"],
                    capture_output=True,
                    text=True,
                    check=True
                )
                try:
                    theta0_str, theta1_str, max_str, r2_str = result.stdout.strip().split()
                    theta0, theta1, max_training_mileage, r2 = float(theta0_str), float(theta1_str), int(max_str), float(r2_str)
                    trained = True
                    print(f"Model updated: θ₀={theta0}, θ₁={theta1}")
                    print(f'Max value of training data: {max_training_mileage}')
                    print(f"Prediction may be unreliable outside training data range.\n")
                    print(f'R² for precision: {r2}')
                except ValueError:
                    print("Error: Could not parse training output.")
                    print("Raw output:\n", result.stdout)
                continue
            try:
                response = int(response)
                if response < 0:
                    print(f'INPUT ERROR: \033[93m{response}\033[00m is not a positive number')
                    continue
                else:
                    if trained == True and response > max_training_mileage:
                        print(f"\033[93mWarning\033[m: \033[93m{response}\033[00m km is outside training data range (max: {max_training_mileage} km)")
                        print(f"Prediction may be unreliable.")
                    answer = linear_model(theta0,theta1,response)
                    print(f'estimatePrice({response}): {answer}\n')
            except ValueError:
                print(f'INPUT ERROR: \033[93m{response}\033[00m is not an integer\n')
    except EOFError:
        print(f'Ctrl+D signal is caught...')
    except KeyboardInterrupt:
        print(f'Ctrl+C signal is caught...')
    finally:
        print(f'Exit the program. Bye!')
        sys.exit(0)