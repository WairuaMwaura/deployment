# File objective 1: Structure the 'wconnection_amount.py' file using a class
# File objective 2: Define another class for getting the utility charges
#
# Import libraries to use
from mysql.connector import connect
from mysql.connector.cursor import MySQLCursorDict
import pandas as pd
from mysql.connector.pooling import PooledMySQLConnection
from pandas import DataFrame, merge, to_datetime, Timedelta
from datetime import date, datetime
from contextlib import contextmanager
#
# Set display options for pandas - to show all columns and full width
pd.set_option('display.max_columns', None)
pd.set_option('display.expand_frame_repr', False)
#
# Connect to the database
#
# 1. Store database connection configuration arguments in a dictionary
db_config: dict[str, str] = {
    'host': 'localhost',
    'user': 'mutall',
    'password': 'mutall@2023',
    'database': 'mutallco_rental',
}


#
# 2. Create a context manager (to help me use `with` statements) to manage the
#   opening and closing of the connection and cursor objects
@contextmanager
def connection_and_cursor_manager():
    #
    # Setup
    conn = connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    #
    # Give control back to the `with` block
    try:
        yield conn, cursor
    #
    # Clean up
    finally:
        cursor.close()
        conn.close()


#
# Define a class that encapsulates all the clients to be invoiced this month
class Client:
    #
    # Define the constructor method
    def __init__(self, month, year):
        self.month: int = month
        self.year: int = year
        self.curr_cutoff: datetime | None = None
        self.prev_cutoff: datetime | None = None
        self.client = self.get_active_clients()

    # Define the methods of the class
    #
    # Get list of all active clients and their respective payment modes from the
    #   database.
    # Define method that gets active clients
    def get_active_clients(self) -> DataFrame:
        #
        # Execute query to select period data from the database
        with connection_and_cursor_manager() as (kon, kasa):
            kasa.execute(
                """
                select
                    *
                from
                    `period`;
                """
            )
            #
            # Fetch results from the database
            period: list[dict] = kasa.fetchall()
            #
            # Create a DataFrame for the fetched result
            period_df: DataFrame = DataFrame(period)
            #
            # Create a numbered list of all periods so we can easily find "previous"
            #   periods.
            period_df["row_number"] = range(len(period_df))
            #
            # Get the row number and cutoff date for the current reporting period.
            current_period = period_df[
                (period_df["month"] == self.month) & (period_df["year"] == self.year)
            ]
            #
            # Throw an error if there is no period for that month.
            if current_period.empty:
                raise ValueError("No matching period found for that month in the database")
            #
            # Get the row number of current period (will use it to get the previous period)
            row_number = current_period.iloc[0]["row_number"]
            #
            # Get current cutoff date and convert it to datetime.datetime object format.
            self.curr_cutoff = pd.to_datetime(current_period.iloc[0]["cutoff"]).to_pydatetime()
            #
            # Get the cutoff date of the previous period (based on the current period above).
            #
            # Get the previous period by subtracting 1 from the row_num of the
            #   current period.
            previous_period = period_df[period_df["row_number"] == row_number - 1]
            #
            # Get the cutoff (date) from the previous period and convert it to datetime format.
            self.prev_cutoff = pd.to_datetime(previous_period.iloc[0]["cutoff"]).to_pydatetime()
            #
            # Prepare agreements:
            #   - Impute null values on the 'terminated' column as "end date" (9999-12-31)
            #       for agreements that are still active (no termination date).
            #   - Keep only agreements marked as valid.
            kasa.execute(
                """
                select
                    *
                from
                    agreement
                where
                    valid = 1;
                """
            )
            valid_agreements: list[dict] = kasa.fetchall()
            valid_agreement_df: DataFrame = DataFrame(valid_agreements)
            #
            # Impute null terminated date values with End of time date as end_date.
            #
            # Get End of time as datetime format.
            # Since pandas datetime64[ns] can only handle dates between 1677-09-21 and 2262-04-11.
            e_o_t = pd.Timestamp("2262-04-11")
            # Convert start dates and end dates to datetime formart
            valid_agreement_df["start_date"] = pd.to_datetime(valid_agreement_df["start_date"])
            valid_agreement_df["end_date"] = pd.to_datetime(
                valid_agreement_df["terminated"].fillna(e_o_t)
            )
            #
            # Link each valid agreement above with a client getting the earliest start date
            #   and the latest end date.
            # Get all Clients.
            kasa.execute("select * from client;")
            client_df = DataFrame(kasa.fetchall())
            client_tenure_df = (
                #
                # Join client and valid_agreements dataframes.
                valid_agreement_df.merge(client_df, on="client", how="inner")
                #
                # Group by client when performing the aggregate functions (i.e., min
                #   and max).
                .groupby("client", as_index=False).agg(
                    name=("name", "first"),
                    start_date=("start_date", "min"),
                    end_date=("end_date", "max")
                )
            )
            #
            # Get the clients who were active during the specified reporting period:
            #   An active client is one whose agreement started on or before the current
            #       cutoff and their agreement ended after the previous cutoff.
            active_client_df = client_tenure_df[
                (client_tenure_df["start_date"] <= self.curr_cutoff)
                & (client_tenure_df["end_date"] > self.prev_cutoff)
                ]
            #
            # Add month and year columns
            active_client_df["month"] = self.month
            active_client_df["year"] = self.year
            return active_client_df
