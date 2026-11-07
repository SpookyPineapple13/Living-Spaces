import os
import datetime
from dotenv import load_dotenv
import pandas as pd
from pandas import DataFrame
import plotly.express as px
from datacommons_client import DataCommonsClient

load_dotenv()

class DataCommonsCLI:
    def __init__(self):
        self.client = DataCommonsClient(api_key=os.environ.get("API_KEY", False))
        self.search_vars = []
        self.geoids = "all"
        self.df = DataFrame()
        self.min = 0; self.max = 0;

    def run(self):
        options = """
--- MENU ---
0. Exit
1. Search data
2. Display data
3. Set search variable(s)
4. Set geoid(s)
5. Normalize data 
"""
        res = ""
        while res != "0":
            print(options)
            res = input("Select: ").strip()

            match res:
                case "0":
                    print("\nTerminating...")
                    break
                case "1": self.search()
                case "2": self.display()
                case "3": self.cols()
                case "4": self.ids()
                case "5": self.normalize_columns()

    def search(self):
        if not self.search_vars:
            input("\nNo variables selected! Please set search variables first. Press Enter to continue: ")
            return

        print("\nFetching data from DataCommons...")
        try:
            if self.geoids == "all":
                self.df = self.client.observations_dataframe(
                    date="latest", 
                    variable_dcids=self.search_vars, 
                    entity_dcids=self.geoids,
                    entity_type="State",
                    parent_entity="country/USA",
                )
            else:
                self.df = self.client.observations_dataframe(
                    date="latest", 
                    variable_dcids=self.search_vars, 
                    entity_dcids=self.geoids
                )
        except Exception as e:
            input(f"\nCould not grab data: {e}\nPress Enter to continue: ")
            return

        if self.df is None or self.df.empty:
            input("\nCould not retrieve the data: empty dataframe. Press Enter to continue: ")
            return

        self.df = self.df.sort_values(by='date', ascending=False)
        self.df = self.df.drop_duplicates(subset=['entity', 'variable'])
        self.df = self.df.sort_values(by="entity", ignore_index=True)

        input("\nData retrieved successfully! Press Enter to continue: ")

    def display(self):
        if self.df.empty:
            input("\nDataFrame is empty. Run a search (Option 1) first. Press Enter to continue: ")
            return

        print("\n", self.df.head())

        print('\nEnter "all" anytime to use the preset plot template that facets variables. By default, facets individual states.')
        x = input("X-Axis: ").strip()
        y = input("Y-Axis: ").strip()
        facet = input("Facet: ").strip()
        scale = input("Independent y-axis scale per subplot? ('y' if wanted): ").strip().lower()

        # Preset logic
        if x == "all" or y == "all" or facet == "all":
            x, y, facet = "entity_name", "value", "variable"
        else:
            x, y, facet = "variable", "value", "entity_name"

        fig = px.histogram(self.df, x=x, y=y, labels={x: x, y: y}, hover_data=["date"], facet_col=facet)
        
        if scale == 'y':
            fig.update_yaxes(matches=None)

        try:
            fig.show()
        except Exception as e:
            print("Error displaying figure:", str(e))

        input("Press Enter to continue: ")

    def cols(self):
        while True:
            self._print_current_vars()
            print('\nCommands: "<variable_dcid>" to add | "remove <variable_dcid>" to remove | "clear" | "exit"')
            res = input("Enter command: ").strip()

            if res.lower() == "exit": break
            elif res.lower() == "clear": self.search_vars.clear()

            elif res.lower().startswith("remove "):
                var_to_remove = res[7:].strip()
                if var_to_remove in self.search_vars: self.search_vars.remove(var_to_remove)
                else: print(f"'{var_to_remove}' not found in search variables.")
            
            elif res == "":
                continue
            else:
                if res not in self.search_vars:
                    self.search_vars.append(res)

        input("\nPress Enter to continue: ")

    def normalize_columns(self, res = ""):
        self._print_current_vars()

        if not res: res = input("Enter the name of the column you'd like to normalize by: ")
        self.set_bounds(res)

        self.df['normal'] = ((self.df['value'] - self.min) / (self.max - self.min)) * 100
        print(self.df['normal'])

    def set_bounds(self, search):
        min = 0; max = 1;
        for row in self.df.itertuples():
            if row.variable == search:
                if row.value > max or not max: max = row.value
                elif row.value < min or not min: min = row.value

        self.min = min
        self.max = max

    def ids(self):
        while True:
            self._print_current_geoids()
            print('\nCommands: "<geoid>" to add | "remove <geoid>" to remove | "all" | "clear" | "exit"')
            res = input("Enter command: ").strip()

            if res.lower() == "exit": break
            elif res.lower() == "all": self.geoids = "all"
            elif res.lower() == "clear": self.geoids = []
            elif res.lower().startswith("remove "):
                id_to_remove = res[7:].strip()
                if isinstance(self.geoids, list):
                    if id_to_remove in self.geoids: self.geoids.remove(id_to_remove)
                    else: print(f"'{id_to_remove}' not found in geoids list.")
                else: print("Cannot remove items while geoids is set to 'all'. Select 'clear' or specify specific IDs first.")
            
            elif res == "": continue
            else:
                if not isinstance(self.geoids, list): self.geoids = []
                if res not in self.geoids: self.geoids.append(res)

        input("\nPress Enter to continue: ")

    def _print_current_vars(self):
        print("\n--- Currently Searching Variables ---")
        if not self.search_vars: print("(None)")
        else:
            for var in self.search_vars: print(f"- {var}")

    def _print_current_geoids(self):
        print("\n--- Currently Searching Geoids ---")
        if self.geoids == "all": print("all (All US States)")
        elif not self.geoids: print("(None)")
        
        else:
            for id_val in self.geoids:
                print(f"- {id_val}")


if __name__ == "__main__":
    app = DataCommonsCLI()
    app.run()