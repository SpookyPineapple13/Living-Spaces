
import os

import pandas as pd
from dotenv import load_dotenv
from datacommons_client import DataCommonsClient


class DataCommonsCore:

    def __init__(self):

        load_dotenv()

        self.client = DataCommonsClient(
            api_key=os.environ.get("API_KEY", False)
        )

        self.search_vars = []
        self.geoids = "all"

        self.df = pd.DataFrame()

    # ========================================================
    # SEARCH
    # ========================================================

    def search(self):

        if not self.search_vars:
            raise ValueError("No variables selected.")

        if self.geoids != "all" and not self.geoids:
            raise ValueError("No GeoIDs selected.")

        if self.geoids == "all":

            df = self.client.observations_dataframe(
                date="latest",
                variable_dcids=self.search_vars,
                entity_dcids="all",
                entity_type="State",
                parent_entity="country/USA",
            )

        else:

            df = self.client.observations_dataframe(
                date="latest",
                variable_dcids=self.search_vars,
                entity_dcids=self.geoids,
            )

        if df is None or df.empty:
            raise ValueError("Data Commons returned an empty DataFrame.")

        df = df.sort_values(
            by="date",
            ascending=False
        )

        df = df.drop_duplicates(
            subset=["entity", "variable"]
        )

        df = df.sort_values(
            by="entity",
            ignore_index=True
        )

        self.df = df.copy()

        # Calculate normalized values for each variable.
        self.normalize_columns()

        return self.df

    # ========================================================
    # NORMALIZATION
    # ========================================================

    def normalize_columns(self):

        """
        Min-max normalization.

        Each variable is normalized independently
        to a range of 0-100.
        """

        if self.df.empty:
            raise ValueError("DataFrame is empty.")

        self.df["normal"] = pd.NA

        for var in self.search_vars:

            mask = self.df["variable"] == var

            values = pd.to_numeric(
                self.df.loc[mask, "value"],
                errors="coerce"
            )

            minimum = values.min()
            maximum = values.max()

            if pd.isna(minimum) or pd.isna(maximum):
                continue

            if maximum == minimum:

                # No variation exists, so all values receive 0.
                normalized = pd.Series(
                    0.0,
                    index=values.index
                )

            else:

                normalized = (
                    (values - minimum) /
                    (maximum - minimum)
                ) * 100

            self.df.loc[mask, "normal"] = normalized

        return self.df

    # ========================================================
    # SCORING
    # ========================================================

    
    def score(self):

        """
        Aggregate normalized variable values into a total score
        for each entity, then normalize those total scores to 0-100.
        """

        if self.df.empty:
            raise ValueError("DataFrame is empty.")

        if "normal" not in self.df.columns:
            raise ValueError("Normalized data is unavailable.")

        # Exclude previously generated score rows.
        source = self.df[
            self.df["variable"] != "score"
        ].copy()

        if source.empty:
            raise ValueError("No source data available for scoring.")

        # Calculate raw aggregate scores.
        scores = (
            source.groupby("entity_name")["normal"]
            .sum(min_count=1)
        )

        if scores.empty:
            raise ValueError("No valid scores could be calculated.")

        # Normalize aggregate scores independently.
        minimum = scores.min()
        maximum = scores.max()

        if maximum == minimum:
            normalized_scores = scores * 0
        else:
            normalized_scores = (
                (scores - minimum) / (maximum - minimum)
            ) * 100

        # Remove old score rows.
        self.df = self.df[
            self.df["variable"] != "score"
        ].copy()

        new_rows = []

        for entity_name, total in scores.items():

            new_rows.append({
                "entity_name": entity_name,
                "variable": "score",
                "variable_name": "Total Score",
                "value": total,
                "normal": normalized_scores[entity_name]
            })

        self.df = pd.concat(
            [self.df, pd.DataFrame(new_rows)],
            ignore_index=True
        )

        if "score" not in self.search_vars:
            self.search_vars.append("score")

        return scores

    # ========================================================
    # PERCENTIZATION
    # ========================================================

    def percentize(self, variable):

        """
        Express every observation as a percentage
        of the maximum value of the selected variable.

        This preserves the behavior of the original CLI.
        """

        if self.df.empty:
            raise ValueError("DataFrame is empty.")

        if not variable:
            raise ValueError("A reference variable is required.")

        reference = self.df[
            self.df["variable"] == variable
        ]

        if reference.empty:
            raise ValueError(
                f"Could not find variable '{variable}'."
            )

        reference_values = pd.to_numeric(
            reference["value"],
            errors="coerce"
        )

        maximum = reference_values.max()

        if pd.isna(maximum) or maximum == 0:
            raise ValueError(
                "Reference variable has an invalid or zero maximum."
            )

        self.df = self.df.copy()

        values = pd.to_numeric(
            self.df["value"],
            errors="coerce"
        )

        self.df["value"] = (values / maximum) * 100

        self.df["variable_name"] = (
            "Percent " + self.df["variable_name"].astype(str)
        )

        return self.df

    # ========================================================
    # VARIABLE MANAGEMENT
    # ========================================================

    def add_variable(self, variable):

        variable = variable.strip()

        if not variable:
            return False

        if variable not in self.search_vars:
            self.search_vars.append(variable)
            return True

        return False

    def remove_variable(self, variable):

        if variable in self.search_vars:
            self.search_vars.remove(variable)
            return True

        return False

    def clear_variables(self):

        self.search_vars.clear()

    # ========================================================
    # GEOID MANAGEMENT
    # ========================================================

    def add_geoid(self, geoid):

        geoid = geoid.strip()

        if not geoid:
            return False

        if self.geoids == "all":
            self.geoids = []

        if geoid not in self.geoids:
            self.geoids.append(geoid)
            return True

        return False

    def remove_geoid(self, geoid):

        if not isinstance(self.geoids, list):
            return False

        if geoid in self.geoids:
            self.geoids.remove(geoid)
            return True

        return False

    def clear_geoids(self):

        self.geoids = []

    def select_all_geoids(self):

        self.geoids = "all"

    # ========================================================
    # DATA MANAGEMENT
    # ========================================================

    def drop_variable(self, variable):

        if self.df.empty:
            raise ValueError("DataFrame is empty.")

        if variable not in self.df["variable"].values:
            raise ValueError(
                f"Variable '{variable}' not found in DataFrame."
            )

        self.df = self.df[
            self.df["variable"] != variable
        ].copy()

        if variable in self.search_vars:
            self.search_vars.remove(variable)

        return self.df

    def save_data(self, filepath="output.csv"):

        if self.df.empty:
            raise ValueError("DataFrame is empty.")

        self.df.to_csv(
            filepath,
            index=False
        )

        return os.path.abspath(filepath)

    # ========================================================
    # UTILITIES
    # ========================================================

    def get_columns(self):

        return list(self.df.columns)

    def get_preview(self, limit=500):

        return self.df.head(limit)

    def get_variables(self):

        if self.df.empty:
            return []

        return self.df["variable"].dropna().unique().tolist()

    def get_entity_names(self):

        if self.df.empty:
            return []

        return self.df["entity_name"].dropna().unique().tolist()
