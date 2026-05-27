"""Standalone SQL-style analysis for Project 3 on the Data Analytics dataset."""

from pathlib import Path
import pandas as pd

DATA_FILE = Path(__file__).with_name('Dataset for Data Analytics.xlsx')
OUTPUT_EXCEL = Path(__file__).with_name('analysis_results.xlsx')
OUTPUT_SUMMARY = Path(__file__).with_name('analysis_summary.txt')


def load_data(path: Path) -> pd.DataFrame:
    """Load the dataset from the local Excel file."""
    if not path.exists():
        raise FileNotFoundError(f'Dataset not found: {path}')
    df = pd.read_excel(path)
    df['Date'] = pd.to_datetime(df['Date'])
    return df


def prepare_derived_data(df: pd.DataFrame) -> pd.DataFrame:
    """Add derived columns to the dataset for SQL-style analysis."""
    out = df.copy()
    out['Year'] = out['Date'].dt.year
    out['Month'] = out['Date'].dt.month
    out['Day'] = out['Date'].dt.day
    out['AvgPricePerUnit'] = out['TotalPrice'] / out['Quantity']
    out['CouponUsed'] = out['CouponCode'].fillna('').astype(str).str.strip() != ''
    return out


def query_overview(df: pd.DataFrame) -> pd.DataFrame:
    """Return overall order and revenue results."""
    return pd.DataFrame([
        {
            'Metric': 'Total Orders',
            'Value': len(df),
        },
        {
            'Metric': 'Total Revenue',
            'Value': df['TotalPrice'].sum(),
        },
        {
            'Metric': 'Average Order Value',
            'Value': df['TotalPrice'].mean(),
        },
    ])


def query_orders_by_status(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby('OrderStatus', as_index=False)
        .agg(OrderCount=('OrderID', 'count'), TotalRevenue=('TotalPrice', 'sum'))
        .sort_values(by='OrderCount', ascending=False)
    )


def query_revenue_by_product(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby('Product', as_index=False)
        .agg(TotalRevenue=('TotalPrice', 'sum'), Orders=('OrderID', 'count'))
        .sort_values(by='TotalRevenue', ascending=False)
    )


def query_avg_order_value_by_payment(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby('PaymentMethod', as_index=False)
        .agg(AvgOrderValue=('TotalPrice', 'mean'), Orders=('OrderID', 'count'))
        .sort_values(by='AvgOrderValue', ascending=False)
    )


def query_revenue_by_referral(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby('ReferralSource', as_index=False)
        .agg(Orders=('OrderID', 'count'), TotalRevenue=('TotalPrice', 'sum'))
        .sort_values(by='TotalRevenue', ascending=False)
    )


def query_monthly_revenue(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(['Year', 'Month'], as_index=False)
        .agg(Orders=('OrderID', 'count'), TotalRevenue=('TotalPrice', 'sum'))
        .sort_values(by=['Year', 'Month'])
    )


def query_coupon_orders(df: pd.DataFrame) -> pd.DataFrame:
    active = df[df['CouponUsed']]
    return (
        active.groupby('CouponCode', as_index=False)
        .agg(Orders=('OrderID', 'count'), TotalRevenue=('TotalPrice', 'sum'))
        .sort_values(by='TotalRevenue', ascending=False)
    )


def save_results(df: pd.DataFrame, output_path: Path, sheet_name: str) -> None:
    df.to_excel(output_path, sheet_name=sheet_name, index=False)


def main() -> None:
    df = load_data(DATA_FILE)
    derived = prepare_derived_data(df)

    outputs = {
        'Overview': query_overview(df),
        'Orders_By_Status': query_orders_by_status(df),
        'Revenue_By_Product': query_revenue_by_product(df),
        'Avg_Order_Value_By_Payment': query_avg_order_value_by_payment(df),
        'Revenue_By_Referral': query_revenue_by_referral(df),
        'Monthly_Revenue': query_monthly_revenue(derived),
        'Coupon_Usage': query_coupon_orders(derived),
        'Derived_Data': derived.head(100),
    }

    with pd.ExcelWriter(OUTPUT_EXCEL, engine='openpyxl') as writer:
        for sheet, result in outputs.items():
            result.to_excel(writer, sheet_name=sheet[:31], index=False)

    summary_lines = [
        f'Loaded {len(df)} rows from {DATA_FILE.name}',
        f'Total revenue: {df["TotalPrice"].sum():.2f}',
        f'Mean order value: {df["TotalPrice"].mean():.2f}',
        '',
        'Top 5 products by revenue:',
    ]
    top_products = query_revenue_by_product(df).head(5)
    for _, row in top_products.iterrows():
        summary_lines.append(f"  {row['Product']}: {row['TotalRevenue']:.2f} ({row['Orders']} orders)")

    with OUTPUT_SUMMARY.open('w', encoding='utf-8') as out:
        out.write('\n'.join(summary_lines))

    print(f'Analysis saved to {OUTPUT_EXCEL}')
    print(f'Summary saved to {OUTPUT_SUMMARY}')


if __name__ == '__main__':
    main()
