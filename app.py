
import asyncio

import pandas as pd
import plotly.express as px

from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical, ScrollableContainer
from textual.widgets import (
    Header,
    Footer,
    Static,
    Label,
    Button,
    Input,
    DataTable,
    TabbedContent,
    TabPane,
)

from core import DataCommonsCore


# ============================================================
# APPLICATION
# ============================================================

class DataCommonsApp(App):

    TITLE = "Data Commons Explorer"
    SUB_TITLE = "Research & Visualization"

    CSS = """
    Screen {
        background: $surface;
    }

    TabbedContent {
        height: 1fr;
    }

    TabPane {
        padding: 1 2;
    }

    .section-title {
        text-style: bold;
        color: $accent;
        margin-bottom: 1;
    }

    .description {
        color: $text-muted;
        margin-bottom: 1;
    }

    .field-label {
        margin-top: 1;
        margin-bottom: 0;
    }

    Input {
        margin-bottom: 1;
    }

    Button {
        margin-right: 1;
        margin-bottom: 1;
    }

    #results-table {
        height: 1fr;
        min-height: 10;
    }

    #status {
        dock: bottom;
        height: 2;
        padding: 0 2;
        border-top: solid $primary;
        background: $surface;
    }

    .info-box {
        border: round $primary;
        padding: 1 2;
        margin-top: 1;
        margin-bottom: 1;
    }

    .command-box {
        border: round $secondary;
        padding: 1 2;
        margin-top: 1;
        margin-bottom: 1;
    }

    Horizontal {
        height: auto;
    }
    """

    BINDINGS = [
        ("ctrl+q", "quit", "Quit"),
        ("ctrl+r", "search", "Search"),
    ]

    # --------------------------------------------------------
    # INITIALIZATION
    # --------------------------------------------------------

    def __init__(self):

        super().__init__()

        self.core = DataCommonsCore()

        self.plot_mode = "variable"
        self.plot_y = "normal"

    # --------------------------------------------------------
    # INTERFACE
    # --------------------------------------------------------

    def compose(self) -> ComposeResult:

        yield Header()

        with TabbedContent(initial="overview", id="tabs"):

            # =================================================
            # OVERVIEW
            # =================================================

            with TabPane("Overview", id="overview"):

                yield Static(
                    "Data Commons Explorer",
                    classes="section-title"
                )

                yield Static(
                    "A research environment for retrieving, "
                    "processing, and visualizing Google Data Commons data."
                )

                yield Static(
                    "CURRENT CONFIGURATION",
                    classes="section-title"
                )

                with Vertical(classes="info-box"):

                    yield Label("Search Variables:")

                    yield Static(
                        "None",
                        id="overview-vars"
                    )

                    yield Label("GeoIDs:")

                    yield Static(
                        "All US States",
                        id="overview-geoids"
                    )

                    yield Label("Retrieved Observations:")

                    yield Static(
                        "0",
                        id="overview-count"
                    )

                    yield Label("Available Variables:")

                    yield Static(
                        "None",
                        id="overview-available"
                    )

                yield Static(
                    "WORKFLOW",
                    classes="section-title"
                )

                yield Static(
                    "1. Configure variables and geographical entities.\n"
                    "2. Retrieve observations from Data Commons.\n"
                    "3. Normalize, score, and process your data.\n"
                    "4. Explore your DataFrame.\n"
                    "5. Generate visualizations and export your results."
                )

            # =================================================
            # SEARCH
            # =================================================

            with TabPane("Search", id="search"):

                yield Static(
                    "Search Configuration",
                    classes="section-title"
                )

                yield Static(
                    "VARIABLE MANAGEMENT",
                    classes="section-title"
                )

                yield Static(
                    "Commands: enter a DCID | remove DCID | clear",
                    classes="description"
                )

                yield Input(
                    placeholder="Enter variable command...",
                    id="variable-command"
                )

                yield Button(
                    "Apply Variable Command",
                    variant="primary",
                    id="apply-variable"
                )

                yield Static(
                    "Currently selected variables:",
                    classes="field-label"
                )

                yield Static(
                    "None",
                    id="variable-list"
                )

                yield Static(
                    "GEOID MANAGEMENT",
                    classes="section-title"
                )

                yield Static(
                    "Commands: enter a GeoID | remove GeoID | "
                    "all | clear",
                    classes="description"
                )

                yield Input(
                    placeholder="Enter GeoID command...",
                    id="geoid-command"
                )

                with Horizontal():

                    yield Button(
                        "Apply GeoID Command",
                        variant="primary",
                        id="apply-geoid"
                    )

                    yield Button(
                        "Select All",
                        id="select-all"
                    )

                yield Static(
                    "Currently selected GeoIDs:",
                    classes="field-label"
                )

                yield Static(
                    "All US States",
                    id="geoid-list"
                )

                yield Static("")

                yield Button(
                    "Run Search",
                    variant="success",
                    id="run-search"
                )

            # =================================================
            # DATA
            # =================================================

            with TabPane("Data", id="data"):

                yield Static(
                    "Retrieved Data",
                    classes="section-title"
                )

                yield Static(
                    "Showing up to 500 rows. The complete "
                    "DataFrame remains available for analysis and export."
                )

                yield DataTable(
                    id="results-table",
                    cursor_type="cell"
                )

            # =================================================
            # ANALYSIS
            # =================================================

            with TabPane("Analysis", id="analysis"):

                yield Static(
                    "CSV IMPORT",
                    classes="section-title"
                )

                yield Static(
                    "Import a previously exported DataFrame."
                )

                yield Input(
                    placeholder="CSV filename (e.g. output.csv)",
                    id="import-path"
                )

                yield Button(
                    "Import CSV",
                    variant="primary",
                    id="import"
                )
                
                yield Static(
                    "Data Analysis",
                    classes="section-title"
                )

                yield Static(
                    "SCORING",
                    classes="section-title"
                )

                yield Static(
                    "Aggregate normalized variable values into "
                    "a total score for each entity."
                )

                yield Button(
                    "Calculate Scores",
                    variant="success",
                    id="score"
                )


                yield Static(
                    "VARIABLE REMOVAL",
                    classes="section-title"
                )

                yield Input(
                    placeholder="Variable DCID to remove",
                    id="drop-variable"
                )

                yield Button(
                    "Drop Variable",
                    variant="warning",
                    id="drop"
                )

                yield Static(
                    "EXPORT",
                    classes="section-title"
                )

                yield Input(
                    value="output.csv",
                    placeholder="Output filename",
                    id="export-path"
                )

                yield Button(
                    "Export CSV",
                    variant="primary",
                    id="export"
                )

            # =================================================
            # PLOTTING
            # =================================================

            with TabPane("Plot", id="plot"):

                yield Static(
                    "Data Visualization",
                    classes="section-title"
                )

                yield Static(
                    "Choose how to group and visualize your data."
                )

                yield Static(
                    "DISPLAY PRESET",
                    classes="section-title"
                )

                with Horizontal():

                    yield Button(
                        "By Variable",
                        id="plot-variable"
                    )

                    yield Button(
                        "By State",
                        id="plot-state"
                    )

                yield Static(
                    "Y-AXIS",
                    classes="section-title"
                )

                with Horizontal():

                    yield Button(
                        "Normalized",
                        id="plot-normal"
                    )

                    yield Button(
                        "Raw Values",
                        id="plot-value"
                    )

                yield Static(
                    "Current settings:",
                    classes="field-label"
                )

                yield Static(
                    "By Variable | Normalized",
                    id="plot-settings"
                )

                yield Button(
                    "Generate Plot",
                    variant="success",
                    id="generate-plot"
                )
                yield Static(
                    "PERCENTIZATION",
                    classes="section-title"
                )

                yield Input(
                    placeholder="Reference variable DCID",
                    id="percent-reference"
                )

                yield Input(
                    placeholder="Target variable DCID or 'all'",
                    id="percent-target"
                )

                yield Button(
                    "Percentize Data",
                    id="percentize"
                )

        yield Static(
            "Ready.",
            id="status"
        )

        yield Footer()

    # ========================================================
    # STATUS AND UI REFRESH
    # ========================================================

    def set_status(self, message: str):

        self.query_one("#status", Static).update(message)

    def refresh_overview(self):

        core = self.core

        variables = (
            ", ".join(core.search_vars)
            if core.search_vars else "None"
        )

        geoids = (
            "All US States"
            if core.geoids == "all"
            else ", ".join(core.geoids)
            if core.geoids else "None"
        )

        available = (
            ", ".join(core.get_variables())
            if not core.df.empty else "None"
        )

        self.query_one("#overview-vars", Static).update(variables)

        self.query_one("#overview-geoids", Static).update(geoids)

        self.query_one("#overview-count", Static).update(
            str(len(core.df))
        )

        self.query_one("#overview-available", Static).update(available)

        self.query_one("#variable-list", Static).update(variables)

        self.query_one("#geoid-list", Static).update(geoids)

    # ========================================================
    # VARIABLE MANAGEMENT
    # ========================================================

    def apply_variable_command(self):

        command = self.query_one(
            "#variable-command", Input
        )

        res = command.value.strip()

        if not res:
            return

        if res.lower() == "clear":

            self.core.clear_variables()
            self.set_status("Cleared all search variables.")

        elif res.lower().startswith("remove "):

            target = res[7:].strip()

            if self.core.remove_variable(target):
                self.set_status(f"Removed variable: {target}")
            else:
                self.set_status(f"Variable '{target}' not found.")

        else:

            if self.core.add_variable(res):
                self.set_status(f"Added variable: {res}")
            else:
                self.set_status(f"Variable '{res}' already exists.")

        command.value = ""
        self.refresh_overview()

    # ========================================================
    # GEOID MANAGEMENT
    # ========================================================

    def apply_geoid_command(self):

        command = self.query_one(
            "#geoid-command", Input
        )

        res = command.value.strip()

        if not res:
            return

        if res.lower() == "all":

            self.core.select_all_geoids()
            self.set_status("Selected all US states.")

        elif res.lower() == "clear":

            self.core.clear_geoids()
            self.set_status("Cleared all GeoIDs.")

        elif res.lower().startswith("remove "):

            target = res[7:].strip()

            if self.core.remove_geoid(target):
                self.set_status(f"Removed GeoID: {target}")
            else:
                self.set_status(f"GeoID '{target}' not found.")

        else:

            if self.core.add_geoid(res):
                self.set_status(f"Added GeoID: {res}")
            else:
                self.set_status(f"GeoID '{res}' already exists.")

        command.value = ""
        self.refresh_overview()

    # ========================================================
    # SEARCH
    # ========================================================

    async def run_search(self):

        self.set_status("Fetching data from Data Commons...")

        table = self.query_one("#results-table", DataTable)

        table.loading = True

        try:

            # Core owns the search configuration.
            # Perform network requests outside the UI thread.

            result = await asyncio.to_thread(
                self.core.search
            )

            self.populate_table()

            self.refresh_overview()

            self.set_status(
                f"Successfully retrieved {len(result)} observations."
            )

        except Exception as e:

            self.set_status(
                f"Search failed: {type(e).__name__}: {e}"
            )

        finally:

            table.loading = False

    # ========================================================
    # DATA TABLE
    # ========================================================

    def populate_table(self):

        table = self.query_one("#results-table", DataTable)

        table.clear(columns=True)

        if self.core.df.empty:
            return

        columns = self.core.get_columns()

        table.add_columns(*columns)

        preview = self.core.get_preview(500)

        rows = []

        for row in preview.itertuples(index=False, name=None):

            rows.append(tuple(
                "" if pd.isna(value) else str(value)
                for value in row
            ))

        table.add_rows(rows)

    # ========================================================
    # SCORING
    # ========================================================

    def calculate_scores(self):

        try:

            scores = self.core.score()

            self.populate_table()
            self.refresh_overview()

            self.set_status(
                f"Scoring complete! Scored {len(scores)} entities."
            )

        except Exception as e:

            self.set_status(
                f"Scoring failed: {type(e).__name__}: {e}"
            )

    # ========================================================
    # PERCENTIZATION
    # ========================================================

    def percentize_data(self):
        reference = self.query_one(
            "#percent-reference", Input
        ).value.strip()

        target = self.query_one(
            "#percent-target", Input
        ).value.strip()

        if not reference or not target:
            self.set_status("Enter both variables.")
            return

        try:
            self.core.percentize(reference, target)

            self.populate_table()
            self.refresh_overview()

            self.set_status(
                f"Percentized {target} by {reference}."
            )

        except Exception as e:

            self.set_status(
                f"Percentization failed: {type(e).__name__}: {e}"
            )

    # ========================================================
    # DROP VARIABLE
    # ========================================================

    def drop_variable(self):

        variable = self.query_one(
            "#drop-variable", Input
        ).value.strip()

        try:

            self.core.drop_variable(variable)

            self.populate_table()
            self.refresh_overview()

            self.set_status(f"Dropped variable: {variable}")

        except Exception as e:

            self.set_status(
                f"Could not drop variable: {e}"
            )

    # ========================================================
    # EXPORT / IMPORT
    # ========================================================

    def export_data(self):

        filepath = self.query_one(
            "#export-path", Input
        ).value.strip()

        if not filepath:

            self.set_status("Please enter an output filename.")
            return

        try:

            path = self.core.save_data(filepath)

            self.set_status(f"Successfully exported data to {path}")

        except Exception as e:

            self.set_status(
                f"Export failed: {type(e).__name__}: {e}"
            )

    def import_csv(self):

        filepath = self.query_one(
            "#import-path", Input
        ).value.strip()

        if not filepath:
            self.set_status("Please enter a CSV filename.")
            return

        try:
            result = self.core.import_data(filepath)

            self.populate_table()
            self.refresh_overview()

            self.set_status(
                f"Imported {len(result)} observations from {filepath}."
            )

        except Exception as e:

            self.set_status(
                f"Import failed: {type(e).__name__}: {e}"
            )

    # ========================================================
    # PLOTTING
    # ========================================================

    def update_plot_settings(self):

        mode = (
            "By Variable"
            if self.plot_mode == "variable"
            else "By State"
        )

        y = (
            "Normalized"
            if self.plot_y == "normal"
            else "Raw Values"
        )

        self.query_one("#plot-settings", Static).update(
            f"{mode} | {y}"
        )

    def set_plot_mode(self, mode):

        self.plot_mode = mode
        self.update_plot_settings()

        self.set_status(f"Plot grouping changed to {mode}.")

    def set_plot_y(self, axis):

        self.plot_y = axis
        self.update_plot_settings()

        self.set_status(f"Plot Y-axis changed to {axis}.")

    def generate_plot(self):

        df = self.core.df

        if df.empty:

            self.set_status("Retrieve data before generating a plot.")
            return

        x = (
            "entity_name"
            if self.plot_mode == "variable"
            else "variable_name"
        )

        facet = (
            "variable_name"
            if self.plot_mode == "variable"
            else "entity_name"
        )

        y = self.plot_y

        required = [x, y, facet]

        missing = [
            column for column in required
            if column not in df.columns
        ]

        if missing:

            self.set_status(
                f"Missing plot columns: {', '.join(missing)}"
            )
            return

        # Only include hover fields that actually exist.
        hover_data = [
            column for column in [
                "normal", "value", "date", "score"
            ]
            if column in df.columns
        ]

        try:

            fig = px.bar(
                df,
                x=x,
                y=y,
                labels={
                    x: x,
                    y: y
                },
                hover_name="entity_name"
                if "entity_name" in df.columns else None,
                hover_data=hover_data,
                facet_col=facet
            )

            fig.update_yaxes(matches=None)

            fig.show()

            self.set_status("Plot generated successfully.")

        except Exception as e:

            self.set_status(
                f"Plot failed: {type(e).__name__}: {e}"
            )

    # ========================================================
    # EVENT HANDLING
    # ========================================================

    async def on_button_pressed(self, event: Button.Pressed):

        match event.button.id:

            # Search configuration

            case "apply-variable":
                self.apply_variable_command()

            case "apply-geoid":
                self.apply_geoid_command()

            case "select-all":
                self.core.select_all_geoids()
                self.refresh_overview()
                self.set_status("Selected all US states.")

            case "run-search":
                await self.run_search()

            # Analysis

            case "score":
                self.calculate_scores()

            case "percentize":
                self.percentize_data()

            case "drop":
                self.drop_variable()

            case "export":
                self.export_data()
            case "import":
                self.import_csv()

            case "percentile":
                self.percentileize_data()

            # Plot presets

            case "plot-variable":
                self.set_plot_mode("variable")

            case "plot-state":
                self.set_plot_mode("state")

            case "plot-normal":
                self.set_plot_y("normal")

            case "plot-value":
                self.set_plot_y("value")

            case "generate-plot":
                self.generate_plot()

    # ========================================================
    # KEYBOARD ACTIONS
    # ========================================================

    async def action_search(self):

        await self.run_search()
