import sys
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import json

def predict_price(mileage, theta0, theta1):
    return theta0 + theta1*mileage

def gradient_descent_step(mileage_scale, price, theta0, theta1, learning_rate):
    
    m = len(mileage_scale)
    total_error0 = 0
    total_error1 = 0

    for i in range(m):
        price_est = predict_price(mileage_scale[i], theta0, theta1)
        error = price_est - price[i]
        total_error0 += error
        total_error1 += error * mileage_scale[i]

    theta0 -= (learning_rate * total_error0 / m)
    theta1 -= (learning_rate * total_error1 / m)
    return theta0, theta1

def compute_loss(mileage_scale, price, theta0, theta1):
    m = len(price)
    total_error = 0
    for i in range(m):
        price_est = predict_price(mileage_scale[i], theta0, theta1)
        total_error += (price_est - price[i]) ** 2
    return total_error / (2 * m)


def train(filename, learning_rate=0.01, epochs=500):
    
    # get data
    df = pd.read_csv(filename)
    mileage = df['km'].values
    price = df['price'].values

    # normalize to 0-1
    mileage_mean = sum(mileage) / len(mileage)
    mileage_std = (sum((x - mileage_mean)**2 for x in mileage) / len(mileage))**0.5
    if mileage_std == 0:
        print("Error: All mileage values are identical. Cannot train model.")
        sys.exit(1)
    mileage_scale = (mileage - mileage_mean) / mileage_std

    # run training
    theta0, theta1 = 0,0
    loss_history = []
    for i in range(epochs):
        theta0, theta1 = gradient_descent_step(mileage_scale, price, theta0, theta1, learning_rate)
        loss = compute_loss(mileage_scale, price, theta0, theta1)
        loss_history.append(loss)

    theta1_rescale = float(theta1 / mileage_std)
    theta0_rescale = float(theta0 - theta1 * mileage_mean / mileage_std)
    return theta0_rescale, theta1_rescale, loss_history

def calculate_r2(actual_prices, predicted_prices):
    mean_actual = actual_prices.mean()
    
    # sum of squared residuals
    SS_res = 0
    for i in range(len(actual_prices)):
        diff = (actual_prices[i] - predicted_prices[i]) ** 2
        SS_res += diff
    
    # total sum of squares
    SS_tot = 0
    for i in range(len(actual_prices)):
        diff = (actual_prices[i] - mean_actual) ** 2
        SS_tot += diff

    # Prevent divide by 0
    if SS_tot == 0:
        return 1.0 if SS_res == 0 else 0.0 

    r2 = 1 - (SS_res / SS_tot)
    return r2

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 train.py <data.csv>")
        sys.exit(1)

    filename = sys.argv[1]

    # Sanity check
    try:
        df = pd.read_csv('data.csv')
        mileage = df['km'].values
        price = df['price'].values
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        sys.exit(1)
    except KeyError as e:
        print(f"Error: Required column {e} missing from CSV.")
        sys.exit(1)
    except ValueError:
        print("Error: CSV contains non-numeric data.")
        sys.exit(1)
    
    if len(mileage) == 0:
        print("Error: Dataset is empty!")
        sys.exit(1)
    
    # Train the model
    theta0, theta1, loss_history= train(filename)

    # BONUS - Precision calculation
    predictions = [predict_price(m, theta0, theta1) for m in mileage]
    r2 = calculate_r2(price, predictions)
    
    # Regression line
    x_line = np.linspace(min(mileage), max(mileage), 100)
    y_line = theta0 + theta1 * x_line

    plt.scatter(mileage, price, color='blue', label='Data')
    plt.plot(x_line, y_line, color='red', label=f'y = {theta0:.2f} + {theta1:.2f}x')
    plt.xlabel('Mileage')
    plt.ylabel('Price')
    plt.legend()
    plt.grid(True)
    plt.savefig(f'scatter_plot.png', dpi=150, bbox_inches='tight')
    plt.close()

    # Print loss history
    plt.plot(loss_history)
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.title('Training Loss Over Time')
    plt.grid(True)
    plt.savefig(f'loss_history.png', dpi=150, bbox_inches='tight')
    plt.close()

    # Print parameters so the caller can capture them
    print(theta0, theta1, max(mileage), r2)

    # Save model data to JSON
    with open('model_params.json', 'w') as f:
        json.dump({
            'theta0': theta0,
            'theta1': theta1,
            'max_mileage': int(max(mileage)),
            'r2': r2
        }, f)
if __name__ == "__main__":
    main()