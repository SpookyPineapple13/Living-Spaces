from datacommons_client import DataCommonsClient

import pandas as pd
from pandas import DataFrame
import plotly.express as px

import os
from dotenv import load_dotenv
load_dotenv()

"""
geoId/32
Count_Person_Male
"""

client = DataCommonsClient(api_key=os.environ.get("API_KEY", False))
search_vars = ["Count_Person_Male", "Count_Person"]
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
    df = client.observations_dataframe(
        date="latest", 
        variable_dcids=search_vars, 
        entity_dcids=geoids,
        entity_type = "State",
        parent_entity="country/USA",
        )
    print(df.head())
    input("Pres Enter to continue: ")

def display():
    print(df.head())
    print("\nDefaults x to \"entity_name\" and y to \"value\"")
    x = input("X-Axis: ") or "entity_name"
    y = input("Y-Axis: ") or "value"

    fig = px.histogram(df, x=x, y=y, labels={x: x, y: y}, facet_col="variable")

    try:fig.show()
    except Exception as e: print("Error: " + str(e))

    input("Pres Enter to continue: ")

# NOTE: Add invalid column checking later
def cols():
    global search_vars
    res = ""
    while (res != "exit"): 
        print("\nEnter \"all\" to select all available OR \"clear\" to clear all selections")
        res = input("\"exit\" to exit loop\nEnter a column name: ")

        match res:
            case "all": search_vars = []
            case "clear": search_vars.clear()
            case "exit": break
            case _: search_vars.append(res)

    print("\nCurrently searching for: ")
    for var in search_vars: print(var)
    input("Press Enter to continue: ")

def ids():
    global geoids
    res = ""
    while (res != "exit"): 
        print("\nEnter \"all\" to select all available OR \"clear\" to clear all selections")
        res = input("\"exit\" to exit loop\nEnter a geoid: ")

        match res:
            case "all": geoids = "all"
            case "clear": geoids.clear()
            case "exit": break
            case _: 
                if isinstance(ids, list) == False: geoids = [] # change to list if currenlty a string ("all")
                geoids.append(res)

    print("\nCurrently searching for: ")
    for id in geoids: print(id)
    input("Press Enter to continue: ")

main()