
import pandas as pd

from src.visualization import (
    create_chart,
    get_chart_recommendations
)


data = {
    "Product": ["Laptop", "Mobile", "Tablet", "Monitor"],
    "Sales": [50000, 75000, 30000, 45000],
    "Profit": [10000, 18000, 5000, 9000],
    "Quantity": [10, 25, 12, 15]
}

df = pd.DataFrame(data)


def main():
    print("Testing chart recommendations...")

    print(get_chart_recommendations(df))

    print("\nTesting Bar Chart...")

    create_chart(
        df,
        chart_type="Bar Chart",
        x="Product",
        y="Sales"
    )

    print("Bar chart created successfully!")

    print("\nTesting Pie Chart...")

    create_chart(
        df,
        chart_type="Pie Chart",
        x="Product",
        y="Sales"
    )

    print("Pie chart created successfully!")

    print("\nTesting Scatter Plot...")

    create_chart(
        df,
        chart_type="Scatter Plot",
        x="Sales",
        y="Profit"
    )

    print("Scatter plot created successfully!")

    print("\nAll visualization tests completed!")


if __name__ == "__main__":
    main()
