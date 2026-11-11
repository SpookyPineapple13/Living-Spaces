import os
import sys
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

5. Score data
6. Percentize data
7. Drop variable
8. Save data"""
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
                case "5": self.score()
                case "6": self.percentize()
                case "7": self.drop_rows()
                case "8": self.save_data()

    def score(self):
        if self.df.empty:
            input("\nDataFrame is empty. Run a search (Option 1) first. Press Enter to continue: ")
            return

        max = len(self.search_vars) * 100
        scores = {}
        
        for row in self.df.itertuples():
            if not row.entity_name in scores: scores[row.entity_name] = 0
            scores[row.entity_name] += row.normal
        print(scores)

        for entity_name, total in scores.items():
            new_row = {
                "entity_name": entity_name,
                "variable": "score",
                "variable_name": "Total Score",
                "value": total
            }
            self.df = pd.concat([self.df, pd.DataFrame([new_row])], ignore_index=False)
            self.search_vars.append("score")

        input("\nData scored successfully! Press Enter to continue: ")

    def save_data(self):
        print(self.df.to_string())
        self.df.to_csv("output.csv", index=False)
        input("\nEnter to continue:")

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
        self.normalize_columns()

        input("\nData retrieved successfully! Press Enter to continue: ")

    def display(self):
        if self.df.empty:
            input("\nDataFrame is empty. Run a search (Option 1) first. Press Enter to continue: ")
            return

        x, y, facet = "entity_name", "value", "variable"
        print("""
1. By Variable
2. By state""")
        res = input("How would you like to display the data: ")

        # Preset logic
        if res == "2": # by state
            x, y, facet = "variable_name", "normal", "entity_name"
        elif res == "1": # by var
            x, y, facet = "entity_name", "normal", "variable_name"

        res = input("Y-Axis Normalized('value' for by value): ") or "normal"
        if res != "normal": y = "value"

        fig = px.bar(self.df, 
                        x=x, y=y, 
                        labels={x : x, y: y}, 
                        hover_name="entity_name",
                        hover_data=["normal", "value", "date", "score"],
                        facet_col=facet)

        try:
            fig.show()
        except Exception as e:
            input("Error displaying figure:", str(e))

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

    def normalize_columns(self):
        for var in self.search_vars:
            self.set_bounds(var)
            for row in self.df.itertuples():
                if row.variable == var: 
                    norm = ((row.value - self.min) / (self.max - self.min)) * 100
                    self.df.loc[row.Index, "normal"] = norm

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

    def percentize(self):
        self._print_current_vars()
        by = input("\nEnter a variable to percentize by: ") or None
        self.set_bounds(by)

        if by:
            for row in self.df.itertuples():
                self.df.loc[row.Index, "variable_name"] = "Percent " + row.variable_name
                self.df.loc[row.Index, "value"] = (row.value / self.max) * 100
        else: input(f"Could not find variable {by}: ")

    def drop_rows(self):
        target = input("\nEnter a target variable to drop: ")
        self.df = self.df[self.df["variable"] != target]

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