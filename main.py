from datacommons_client import DataCommonsClient

import pandas as pd
from pandas import DataFrame
import plotly.express as px

import os
import datetime
from dotenv import load_dotenv
load_dotenv() # load env vars

client = DataCommonsClient(api_key=os.environ.get("API_KEY", False))
search_vars = []
geoids = "all"
df = DataFrame()

def main(): 
    options = """
0. exit
1. search data
2. display data
3. set search column(s)
4. set geoid(s)
"""

    res = ""
    while (res != "0"):
        print(options)
        res = input("Select: ")

        match res:
            case "0": exit()
            case "1": search()
            case "2": display()
            case "3": cols()
            case "4": ids()
        
def exit():
    print("\nTerminating")

def search():
    global df
    try:
        if geoids == "all":
            df = client.observations_dataframe(
                date="2025", 
                variable_dcids=search_vars, 
                entity_dcids=geoids,
                entity_type = "State",
                parent_entity="country/USA",
            )
        else:
            df = client.observations_dataframe(
                date="latest", 
                variable_dcids=search_vars, 
                entity_dcids=geoids
            )
    except Exception as e:
        input("\nCould not grab data: " + str(e))

    if df.empty: input("Could not retrieve the data: empty dataframe "); return
    df = df.sort_values(by='date', ascending=False)
    df = df.drop_duplicates(subset=['date', 'entity', 'variable'])
    df = df.sort_values(by="entity")

    print(df.head())
    input("Pres Enter to continue: ")

def display():
    print(df.head())

    print("\nEnter \"all\" anytime to use the preset plot template that facets variables. By default, facets individual states")
    x = input("X-Axis: ")
    y = input("Y-Axis: ")
    facet = input("Facet: ")

    # facet for variables preest
    if x == "all" or y == "all" or facet == "all": 
        x = "entity_name"
        y = "value"
        facet = "variable"
    else: # preset for individual states
        x = "variable"
        y = "value"
        facet = "entity_name"

    fig = px.histogram(df, x=x, y=y, labels={x: x, y: y}, hover_data="date", facet_col=facet)
    fig.update_yaxes(matches=None)

    try:fig.show()
    except Exception as e: print("Error: " + str(e))

    input("Pres Enter to continue: ")

# NOTE: Add invalid column checking later
def cols():
    global search_vars
    res = ""
    while (res != "exit"): 
        print("\nEnter \"clear\" to clear all selections")
        res = input("\"exit\" to exit loop\nEnter a column name: ").strip()

        match res:
            case "all": search_vars = []
            case "clear": search_vars.clear()
            case "exit": break
            case "": continue
            case _: search_vars.append(res)

    print("\nCurrently searching for: ")
    for var in search_vars: print(var)
    input("Press Enter to continue: ")

# NOTE: Add invalid goeid checking later
def ids():
    global geoids
    res = ""
    while (res != "exit"): 
        print("\nEnter \"all\" to select all available OR \"clear\" to clear all selections")
        res = input("\"exit\" to exit loop\nEnter a geoid: ").strip()

        match res:
            case "all": geoids = "all"
            case "clear": geoids.clear()
            case "exit": break
            case "": continue
            case _: 
                if isinstance(geoids, list) == False: geoids = [] # change to list if currenlty a string ("all")
                geoids.append(res)

    print("\nCurrently searching for: ")
    for id in geoids: print(id)
    input("Press Enter to continue: ")

main()